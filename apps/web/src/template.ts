interface Column {
  id: string
  name: string
  type: 'text'
  required: boolean
  source: 'filename' | 'ocr'
  extract?: { method: 'anchor', keywords: string[], direction: 'right' }
}
export interface Template {
  schema_version: '1.0'
  row_mode: 'one_image_one_row'
  name: string
  fields: Column[]
}
export const meta = ['来源图片', '状态', '原因']

function record(input: unknown, keys: string[]): Record<string, unknown> {
  if (!input || typeof input !== 'object' || Array.isArray(input)
    || Object.keys(input).some(k => !keys.includes(k))) {
    throw Error('模板格式错误或包含不支持的字段')
  }
  return input as Record<string, unknown>
}

function label(value: unknown) {
  if (typeof value !== 'string' || !value.trim() || Array.from(value.trim()).length > 128
    || /[\x00-\x1f]/.test(value.trim())) throw Error('名称和关键词须为 1–128 个可见字符')
  return value.trim()
}

// Mirror the V1 contract on import so editing cannot silently drop unsupported rules.
export function parseTemplate(input: unknown): Template {
  const t = record(input, ['schema_version', 'name', 'row_mode', 'fields'])
  if (t.schema_version !== '1.0' || t.row_mode !== 'one_image_one_row') {
    throw Error('请选择 1.0 版一图一行模板')
  }
  if (!Array.isArray(t.fields) || !t.fields.length || t.fields.length > 128) {
    throw Error('请设置 1–128 个字段')
  }
  const ids = new Set<string>()
  const names = new Set(meta)
  const fields = t.fields.map(raw => {
    const f = record(raw, ['name', 'source', 'id', 'type', 'extract', 'required'])
    const id = label(f.id), name = label(f.name)
    if (ids.has(id) || names.has(name)) throw Error('字段 ID 或列名重复，请避开来源图片、状态、原因')
    ids.add(id)
    names.add(name)
    const { required = false, type = 'text', source } = f
    if (typeof required !== 'boolean' || type !== 'text'
      || (source !== 'filename' && source !== 'ocr')) throw Error('仅支持文本型 OCR 或文件名字段')
    const column: Column = { id, name, required, source, type }
    if (source === 'ocr') {
      const a = record(f.extract, ['method', 'direction', 'keywords'])
      if (a.method !== 'anchor' || (a.direction !== undefined && a.direction !== 'right')
        || !Array.isArray(a.keywords) || !a.keywords.length || a.keywords.length > 32) {
        throw Error('每个 OCR 字段需有 1–32 个向右取值的定位词')
      }
      column.extract = { method: 'anchor', direction: 'right', keywords: a.keywords.map(label) }
    } else if (f.extract != null) throw Error('文件名字段不能包含关键词规则')
    return column
  })
  return { schema_version: '1.0', name: label(t.name), row_mode: 'one_image_one_row', fields }
}

export function checkBatch(files: File[]) {
  const names = new Set<string>()
  if (files.length > 200) throw Error('每批最多 200 张图片')
  let size = 0
  for (const file of files) {
    const name = file.name.toLowerCase()
    if (!/\.(jpg|jpeg|png|bmp|webp|tiff?)$/.test(name)) throw Error('不支持的图片格式：' + file.name)
    if (names.has(name)) throw Error('图片重名：' + file.name)
    names.add(name)
    if (file.size > 20 * 1024 ** 2) throw Error('图片超过 20 MiB：' + file.name)
    size += file.size
  }
  if (size > 200 * 1024 ** 2) throw Error('图片总大小超过 200 MiB')
}
