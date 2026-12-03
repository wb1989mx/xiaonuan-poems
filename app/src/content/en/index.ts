import type { EnUnit } from '../../types'

/** 英语单元：一个单元一个 JSON，与诗词同一套资源目录约定 */
const modules = import.meta.glob('./units/*.json', { eager: true }) as Record<
  string,
  { default: EnUnit }
>

export const units: EnUnit[] = Object.values(modules)
  .map((m) => m.default)
  .sort((a, b) => a.unitNo - b.unitNo)

export function findUnit(id: string | undefined): EnUnit | undefined {
  return units.find((u) => u.id === id)
}

/** 单元号：Starter 单元（unitNo 0）不写 Unit 0 */
export function enUnitLabel(unit: EnUnit): string {
  return unit.unitNo === 0 ? 'Starter' : `Unit ${unit.unitNo}`
}

/** 英语素材：public/assets/en/{id}/... */
export function enUrl(unit: EnUnit, file: string): string {
  return `${import.meta.env.BASE_URL}assets/en/${unit.id}/${file}`
}

export function enScene(unit: EnUnit, i: number): string {
  const n = Math.min(Math.max(i, 0), unit.scenes.length - 1)
  return enUrl(unit, `${unit.scenes[n]}.webp`)
}

export function enSticker(unit: EnUnit): string {
  return enUrl(unit, `${unit.sticker}.webp`)
}

export function enWordImg(unit: EnUnit, w: { img: string }): string {
  return enUrl(unit, `${w.img}.webp`)
}

export function enAudio(unit: EnUnit, key: string): string {
  return enUrl(unit, `${key}.m4a`)
}
