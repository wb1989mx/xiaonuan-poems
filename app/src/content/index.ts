import type { LineGroup, Poem } from '../types'

const modules = import.meta.glob('./poems/*.json', { eager: true }) as Record<
  string,
  { default: Poem }
>

export const poems: Poem[] = Object.values(modules)
  .map((m) => m.default)
  .sort((a, b) => a.id.localeCompare(b.id))

export function findPoem(id: string | undefined): Poem | undefined {
  return poems.find((p) => p.id === id)
}

/** 素材 URL：素材由 工具/build_assets.py 生成到 public/assets */
export function asset(path: string): string {
  return `${import.meta.env.BASE_URL}assets/${path}`
}

export function sceneUrl(poem: Poem, i: number): string {
  return asset(`poems/${poem.id}/${poem.scenes[i]}.webp`)
}

export function audioUrl(poem: Poem, key: string): string {
  return asset(`poems/${poem.id}/${key}.m4a`)
}

export function stickerUrl(poem: Poem): string {
  return asset(`poems/${poem.id}/${poem.sticker}.webp`)
}

/** 句组：没写 groups 的诗，一句一组、一句一景 */
export function groupsOf(poem: Poem): LineGroup[] {
  if (poem.groups && poem.groups.length) return poem.groups
  return poem.lines.map((_, i) => ({ scene: i, lines: [i] }))
}

/** 某一句该用第几张场景图 */
export function sceneIndexOfLine(poem: Poem, line: number): number {
  const g = groupsOf(poem).find((gr) => gr.lines.includes(line))
  const i = g ? g.scene : line
  return Math.min(Math.max(i, 0), poem.scenes.length - 1)
}

/** 一组句子的整段文字，用于排一排的牌面（去掉句末标点，句间用逗号） */
export function groupText(poem: Poem, g: LineGroup): string {
  return g.lines
    .map((i) => poem.lines[i].text.replace(/[，。？！、；：]$/, ''))
    .join('，')
}
