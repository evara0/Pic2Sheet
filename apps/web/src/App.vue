<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
import { ElSwitch } from 'element-plus'
import 'element-plus/es/components/switch/style/css'
import { Plus, ScanLine, FileSpreadsheet, ImagePlus, ArrowDownToLine, ArrowUpFromLine,
  Trash2, X, LoaderCircle, CheckCircle2, Images, Columns3, ArrowUp } from 'lucide-vue-next'
import { parseTemplate, checkBatch, meta, type Template } from './template'
import sample from '../../../templates/equipment/serial.p2s.json'

const template = ref<Template>(parseTemplate(sample))
const picker = ref<HTMLInputElement>()
const importer = ref<HTMLInputElement>()
const images = shallowRef<File[]>([])
const dragging = ref(false)
const busy = ref(false)
const error = ref('')
const result = shallowRef<{blob: Blob, name: string, counts: string, rows: string[][]}>()
const columns = computed(() => [...template.value.fields.map(f => f.name || '未命名'), ...meta])
function fail(e: unknown) {
  error.value = e instanceof Error ? e.message : String(e)
}
function addImages(list?: FileList | null) {
  dragging.value = false
  if (!list?.length || busy.value) return
  try {
    const batch = [...images.value, ...list]
    checkBatch(batch)
    images.value = batch
    error.value = ''
    result.value = undefined
  } catch (e) { fail(e) }
  finally { if (picker.value) picker.value.value = '' }
}
function addField() {
  let n = template.value.fields.length + 1
  while (template.value.fields.some(f => f.id === 'field_' + n)) n++
  template.value.fields.push({ id:'field_' + n, name:'', type:'text', required:true, source:'ocr',
    extract:{ method:'anchor', direction:'right', keywords:[] } })
}
function sourceChanged(i: number) {
  const f = template.value.fields[i]
  if (f.source === 'filename') delete f.extract
  else f.extract = { method:'anchor', direction:'right', keywords: f.name ? [f.name] : [] }
}
function download(blob: Blob, name: string) {
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = name
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 60000)
}
async function importTemplate() {
  const file = importer.value?.files?.[0]
  if (!file) return
  try {
    if (file.size > 4 * 1024 ** 2) throw Error('模板超过 4 MiB')
    if (file.name.toLowerCase().endsWith('.xlsx')) {
      const rows = await readWorkbook(file)
      const names = (rows[0] || []).map(s => s.trim()).filter(Boolean).filter(s => !meta.includes(s))
      if (!names.length) throw Error('第一个工作表的第一行没有可用列名')
      template.value = parseTemplate({ schema_version:'1.0', name:file.name.replace(/\.xlsx$/i, ''), row_mode:'one_image_one_row',
        fields:names.map((name, i) => ({ id:'field_' + (i + 1), name, type:'text', source:'ocr', required:false,
          extract:{ method:'anchor', direction:'right', keywords:[name] } })) })
    } else {
      template.value = parseTemplate(JSON.parse(await file.text()))
    }
    result.value = undefined
    error.value = ''
  } catch (e) { fail(e) }
  finally { if (importer.value) importer.value.value = '' }
}
async function readWorkbook(file: Blob): Promise<string[][]> {
  const form = new FormData()
  form.append('file', file, 'workbook.xlsx')
  const response = await fetch('/api/workbook', { method:'POST', body:form })
  const data = await response.json()
  if (!response.ok) throw Error(data.detail || '读取 Excel 失败')
  return data.rows
}
function saveTemplate() {
  try {
    const t = parseTemplate(template.value)
    download(new Blob([JSON.stringify(t, null, 2)], { type:'application/json' }), t.name + '.p2s.json')
    error.value = ''
  } catch (e) { fail(e) }
}
async function run() {
  error.value = ''
  result.value = undefined
  try {
    const t = parseTemplate(template.value)
    const form = new FormData()
    form.append('template', JSON.stringify(t))
    for (const file of images.value) form.append('files', file)
    busy.value = true
    const resp = await fetch('/api/run', { method:'POST', body:form })
    if (!resp.ok) {
      const msg = (await resp.json().catch(() => ({}))).detail
      throw Error(typeof msg === 'string' ? msg : '识别失败，请检查服务与模板 (' + resp.status + ')')
    }
    const counts = ['Total','Ok','Review','Failed'].map(k => resp.headers.get('X-' + k) ?? '—')
    const blob = await resp.blob()
    const rows = await readWorkbook(blob)
    result.value = { blob, rows:rows.slice(1), name:t.name + '.xlsx',
      counts: '共 ' + counts[0] + ' 张　正常 ' + counts[1] + '　待复核 ' + counts[2] + '　失败 ' + counts[3] }
  } catch (e) { fail(e) }
  finally { busy.value = false }
}
</script>

<template>
  <header><nav>
    <strong><ScanLine /> Pic2Sheet</strong>
    <span class="navtitle">批量识别</span>
    <span class="status">本地 OCR</span><small>v0.1</small>
  </nav></header>
  <main>
    <div class="row title"><h1>图片转 Excel</h1><small>一张图片生成一行数据</small></div>
    <fieldset :disabled="busy" @input="result = undefined">
      <section class="photos">
        <h2><Images/> 导入图片 <small>{{ images.length }} / 200</small>
          <button v-if="images.length" class="end" @click="images=[]; result=undefined; error=''">清空</button>
        </h2>
        <input ref="picker" hidden type="file" multiple accept=".jpg,.jpeg,.png,.bmp,.webp,.tif,.tiff" @change="addImages(picker?.files)">
        <button class="drop" :class="{ dragging, compact:images.length }" @click="picker?.click()"
          @dragover.prevent="dragging=true" @dragleave="dragging=false" @drop.prevent="addImages($event.dataTransfer?.files)">
          <ImagePlus/> {{ images.length ? '继续添加图片' : '拖入图片，或点击选择' }}
          <small v-if="!images.length">JPG · PNG · BMP · WebP · TIFF</small>
        </button>
        <ul v-if="images.length">
          <li v-for="f in images" :key="f.name">
            <span :title="f.name">{{ f.name }}</span><small>{{ Math.ceil(f.size / 1024) }} KB</small>
            <button :aria-label="'移除 '+f.name" @click="images=images.filter(i=>i!==f); result=undefined; error=''"><X/></button>
          </li>
        </ul>
        <small class="note">单张 ≤ 20 MiB · 每批 ≤ 200 MiB</small>
      </section>
      <section class="editor">
        <h2><Columns3/> 提取模板
          <input ref="importer" type="file" hidden accept=".json,.xlsx" @change="importTemplate">
          <button class="end" @click="importer?.click()"><ArrowUpFromLine/> 导入模板</button>
          <button @click="saveTemplate"><ArrowDownToLine/> 导出模板</button>
        </h2>
        <label>模板名称 <input v-model="template.name" maxlength="128"></label>
        <div class="grid labels"><span>Excel 列名</span><span>取值方式</span><span>定位词（每行一个）</span><span>必填</span></div>
        <div v-for="(f,i) in template.fields" :key="f.id" class="grid">
          <input v-model="f.name" :aria-label="'列名 '+(i+1)" placeholder="列名">
          <select v-model="f.source" :aria-label="'取值方式 '+(i+1)" @change="sourceChanged(i)">
            <option value="ocr">关键词右侧</option><option value="filename">文件名</option>
          </select>
          <textarea v-if="f.extract" :aria-label="'定位词 '+(i+1)" :value="f.extract.keywords.join('\n')" rows="2" placeholder="如：编号"
            @input="f.extract.keywords=($event.target as HTMLTextAreaElement).value.split('\n')" />
          <small v-else>含文件扩展名</small>
          <ElSwitch v-model="f.required" :disabled="busy" :aria-label="'必填 '+(i+1)"/>
          <button :disabled="i===0" aria-label="上移" @click="template.fields.splice(i-1,0,...template.fields.splice(i,1)); result=undefined"><ArrowUp/></button>
          <button :disabled="template.fields.length===1" aria-label="删除列" @click="template.fields.splice(i,1); result=undefined"><Trash2/></button>
        </div>
        <button class="add" :disabled="template.fields.length>=128" @click="addField(); result=undefined"><Plus/> 添加列</button>
      </section>
    </fieldset>
    <section class="output">
      <h2><FileSpreadsheet/> 输出预览 <small>自动追加来源、状态与原因</small></h2>
      <div class="preview-container" aria-label="识别结果">
        <table class="preview-table" :style="{ minWidth: `${columns.length * 150}px` }">
          <thead><tr><th v-for="(c,i) in columns" :key="i" scope="col" :class="{ fixed:i>=template.fields.length }">{{ c }}</th></tr></thead>
          <tbody><tr v-for="(row, index) in result?.rows" :key="index">
            <td v-for="(_, i) in columns" :key="i" :title="row[i] || ''">{{ row[i] || '—' }}</td>
          </tr></tbody>
        </table>
      </div>
      <p v-if="error" role="alert">{{ error }}</p>
      <div class="row actions">
        <span v-if="result" role="status"><CheckCircle2/> {{ result.counts }}</span>
        <small v-else>{{busy ? '正在本机处理，请保持窗口打开' : '识别完成后可下载 XLSX 文件'}}</small>
        <button v-if="result" class="primary" @click="download(result.blob,result.name)"><ArrowDownToLine/> 下载 Excel</button>
        <button v-else class="primary" :disabled="busy||!images.length" @click="run"><LoaderCircle v-if="busy" class="spin"/><ScanLine v-else/> {{busy?'识别中':'开始识别'}}</button>
      </div>
    </section>
  </main>
</template>
