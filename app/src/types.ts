export interface Line {
  text: string
  chars: string[]
  pinyin: string[]
  meaning: string
  audio: string
}

/** 句组：几句共用一张场景图。没有 groups 的诗按「一句一景」处理 */
export interface LineGroup {
  scene: number
  lines: number[]
}

export interface Poem {
  id: string
  title: string
  author: string
  dynasty: string
  lead: string
  lines: Line[]
  talk: string[]
  audioFull: string
  scenes: string[]
  sticker: string
  groups?: LineGroup[]
}
