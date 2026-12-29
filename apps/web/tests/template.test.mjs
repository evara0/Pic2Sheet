import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { parseTemplate, checkBatch } from '../src/template.ts'

const sample = JSON.parse(readFileSync(new URL('../../../templates/equipment/serial.p2s.json', import.meta.url), 'utf8'))
test('shared template preserves field IDs, aliases and defaults', () => {
  const t = parseTemplate(sample)
  assert.deepEqual(parseTemplate(JSON.parse(JSON.stringify(t))), t)
  assert.deepEqual(t.fields.map(f => f.id), ['serial', 'file'])
  assert.deepEqual(t.fields[0].extract.keywords, ['编号', 'SN'])
  assert.equal(t.fields[1].required, false)
})
test('invalid imports are rejected before replacing the editor', () => {
  for (const patch of [{name:'原因'}, {id:'file'}, {source:'filename'}, {extra:true}, {type:'number'}]) {
    assert.throws(() => parseTemplate({...sample, fields:[{...sample.fields[0],...patch},sample.fields[1]]}))
  }
  assert.throws(() => parseTemplate({...sample, schema_version:'2'}))
})
test('batch limits and case insensitive duplicate check', () => {
  checkBatch([new File([], 'a.JPG')])
  assert.throws(() => checkBatch([new File([], 'a.JPG'), new File([], 'A.jpg')]))
  assert.throws(() => checkBatch([{name:'a.png',size:21*1024**2}]))
})
