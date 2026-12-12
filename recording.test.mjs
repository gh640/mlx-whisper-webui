import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import test from 'node:test'
import { runInNewContext } from 'node:vm'

const html = readFileSync(new URL('./index.html', import.meta.url), 'utf8')
const script = html.split('<script>')[1].split('</script>')[0]

test('failed and empty recordings preserve the previous clip and allow retry', async () => {
  const elements = {}
  const document = { querySelector: key => elements[key] ??= {} }
  let recorder, stopped = 0
  class MediaRecorder {
    start() { recorder = this }
    stop() { this.onstop() }
  }
  const stream = { getTracks: () => [{ stop: () => stopped++ }] }
  const navigator = { mediaDevices: { getUserMedia: async () => stream } }
  runInNewContext(script, { document, navigator, MediaRecorder, window: { MediaRecorder }, URL, Blob })

  const player = elements.audio
  const record = elements['#record']
  const file = elements['#file']
  Object.assign(player, {
    load() {}, removeAttribute() {}, pause() { this.paused = true }
  })
  file.files = [new Blob(['previous'])]
  file.onchange()
  const previous = player.src
  elements.textarea.value = 'previous transcript'

  for (const outcome of ['error', 'empty', 'success']) {
    player.paused = false
    await record.onclick()
    assert.ok(player.paused && player.inert)
    assert.ok(elements['#send'].disabled)
    if (outcome === 'error') recorder.onerror()
    if (outcome !== 'empty') recorder.ondataavailable({ data: new Blob(['new']) })
    if (outcome === 'error') recorder.onstop()
    else await record.onclick()
    assert.ok(!player.inert && !record.disabled && !elements['#send'].disabled)
    if (outcome !== 'success') {
      assert.match(elements['#status'].textContent, /failed/)
      assert.equal(player.src, previous)
      assert.equal(elements.textarea.value, 'previous transcript')
    }
  }
  assert.equal(stopped, 3)
  assert.notEqual(player.src, previous)
  assert.equal(elements.textarea.value, '')
  elements['#clear'].onclick()
})
