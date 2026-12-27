// Public links from the QR cards in 校园导览 → 全景导览 → 西丽湖.
// Use the actual title at the destination. Some list captions are older.
export const panoramas = [
  [15557, '东湖上空', [0, 3, 7, 14, 15, 19, 22, 25, 27]],
  [15559, '球场上空', [9, 11, 21, 23, 26]],
  [15554, '正门航拍', []],
  [15555, '厚德楼门前上空', [16]],
  [15556, '大运广场上空', [17]],
  [15558, '体育馆上空', []],
  [14177, '东湖宿舍楼拐角', [20, 24]],
  [14175, '东湖边十字路口', [13]],
  [14176, '柳园餐厅湖侧', []],
  [14195, '柳园餐厅入口', []],
  [14170, '园区校门', [1]],
  [14171, '厚德楼前广场', [2, 12]],
  [14172, '大运广场', [5]],
  [14239, '日新楼', [4, 18]],
  [14201, '图书馆', [6]],
  [14181, '体育馆', [10]],
  [14179, '足球场', [8]],
  [14180, '篮球场', []],
  [14221, '信息楼', []],
  [14173, '信息楼拐角', []],
]
const url = (id) => 'https://gis.szpu.edu.cn/pano/#/?panoid=' + id

export function panoramaAt(campus, view) {
  const el = document.querySelector('#panoLink')
  const panorama = campus==='east' && panoramas.find(row=>row[2].includes(view))
  el.hidden = !panorama
  if (!panorama) {el.removeAttribute('href');return}
  const [id,name] = panorama
  const title = '校方全景 · ' + name + (id === 14177 ? '（早期）' : '')
  el.href = url(id)
  el.querySelector('span').textContent = title
  el.setAttribute('aria-label',title+'，在新窗口打开')
}

export function fillPanoramas() {
  for (const [id,name] of panoramas) {
    const link=document.createElement('a')
    link.href=url(id)
    link.textContent=name
    link.target='_blank'
    link.rel='noopener'
    document.querySelector(id>=15554?'#airList':'#streetList').append(link)
  }
}

