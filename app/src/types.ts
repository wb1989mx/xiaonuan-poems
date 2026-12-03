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

/* ---------- 英语模块（M7 起）与诗词并行，不改动上面的 Poem ---------- */

export interface EnWord {
  word: string   // apple
  ipa: string    // ˈæpl
  zh: string     // 苹果
  img: string    // word-01
  audio: string  // w1
}

export interface EnLine {
  text: string   // Hello! I'm Nuan.
  zh: string     // 你好！我是小暖。
  audio: string  // l1
}

export interface EnChant {
  lines: string[]      // chant 逐句英文（不配中文，跟读用）
  audio: string        // 整段音频 key
}

export interface EnUnit {
  id: string        // E1U1
  unitNo: number    // 1
  title: string     // Hello!
  zhTitle: string   // 你好！
  lead: string      // 先听一句
  words: EnWord[]
  lines: EnLine[]
  chant?: EnChant
  scenes: string[]  // s1..s4
  sticker: string
  parentTips: string[]
}
