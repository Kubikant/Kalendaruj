const STORAGE_KEY = 'kalendarEvents'
const DEFAULT_EVENTS = `{
  "narodeninyMeniny": {
    "01/01": "Ján Novák - narodeniny (1972)",
    "30/06": "Janenka Nová - meniny"
  },
  "umrtia": {
    "04/02": "Ján Novák st. - výročie úmrtia (2022)"
  },
  "vyrociaSvadby": {
    "08/02": "Ján Novák st. a Janenka Nová - výročie svadby (2000)"
  }
}`

const editor = document.getElementById('json-editor')
const days = document.querySelectorAll('.den')

function debounce(fn, delay) {
  let timer
  return (...args) => {
    clearTimeout(timer)
    timer = setTimeout(() => fn(...args), delay)
  }
}

function applyEvents(text) {
  let events = {}
  try {
    events = text.trim() === '' ? {} : JSON.parse(text)
  } catch (e) {
    console.error('Invalid JSON:', e)
    return
  }

  days.forEach((day) => {
    const date = day.dataset.date
    for (const field of ['narodeninyMeniny', 'umrtia', 'vyrociaSvadby']) {
      day.querySelector(`[data-field="${field}"]`).textContent = events[field]?.[date] || ''
    }
  })
}

function saveAndApply(text) {
  localStorage.setItem(STORAGE_KEY, text)
  applyEvents(text)
}

editor.value = localStorage.getItem(STORAGE_KEY) || DEFAULT_EVENTS
applyEvents(editor.value)

editor.addEventListener('input', debounce(() => saveAndApply(editor.value), 300))

document.getElementById('reset-json').addEventListener('click', () => {
  editor.value = DEFAULT_EVENTS
  saveAndApply(editor.value)
})

document.getElementById('json-input').addEventListener('change', (event) => {
  const file = event.target.files[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = (e) => {
    editor.value = JSON.stringify(JSON.parse(e.target.result), null, 2)
    saveAndApply(editor.value)
  }
  reader.readAsText(file)
})

document.getElementById('image-input').addEventListener('change', (event) => {
  const invalid = []
  for (const file of event.target.files) {
    const week = file.name.split('.')[0]
    const isValid = /^([1-9]|[1-4][0-9]|5[0-5])$/.test(week)
    if (!isValid) {
      invalid.push(file.name)
      continue
    }
    const slot = document.querySelector(`.fotka[data-week="${week}"]`)
    if (!slot) continue
    const reader = new FileReader()
    reader.onload = (e) => setPhoto(slot, e.target.result, file)
    reader.readAsDataURL(file)
  }
  if (invalid.length > 0) {
    alert(`Nesprávne názvy: ${invalid.join(', ')}.\nObrázky musia mať názov 1.jpg - 55.jpg.`)
  }
  event.target.value = ''
})

async function setPhoto(slot, src, file = null) {
  slot.querySelector('img').src = src
  slot.querySelector('.reset-button').style.display = src === 'static/default.jpeg' ? 'none' : 'flex'
  const dateEl = slot.querySelector('.fotka-datum')
  dateEl.textContent = ''

  if (!file) return
  const exif = await exifr.parse(file, {
    pick: ['DateTimeOriginal', 'CreateDate', 'DateCreated'],
    xmp: true
  }).catch(() => null)

  const raw = exif?.DateTimeOriginal || exif?.CreateDate || exif?.DateCreated
  const d = raw instanceof Date ? raw : raw ? new Date(raw) : null

  if (d && !isNaN(d) && slot.querySelector('img').getAttribute('src') === src) {
    dateEl.textContent = d.toLocaleString('sk-SK', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }
}

document.querySelectorAll('.fotka').forEach((slot) => {
  const img = slot.querySelector('img')
  const input = slot.querySelector('.fotka-input')
  const resetButton = slot.querySelector('.reset-button')

  img.addEventListener('click', () => input.click())
  input.addEventListener('change', () => {
    const file = input.files[0]
    if (!file) return
    const reader = new FileReader()
    reader.onload = (e) => setPhoto(slot, e.target.result, file)
    reader.readAsDataURL(file)
  })
  resetButton.addEventListener('click', (e) => {
    e.stopPropagation()
    setPhoto(slot, 'static/default.jpeg')
  })
})

document.getElementById('print').addEventListener('click', () => window.print())