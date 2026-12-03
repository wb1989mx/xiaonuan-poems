import { useEffect } from 'react'
import type { EnUnit } from '../../types'
import { enAudio, enSticker, enUnitLabel } from '../../content/en'
import { playAudio } from '../../lib/audio'
import { enMarkFinished } from '../../lib/progress'
import { go } from '../../lib/router'
import { Chrome } from '../../components/Frame'

/** 完成：发贴纸，进贴纸册 */
export function EnDone({ unit }: { unit: EnUnit }) {
  useEffect(() => {
    enMarkFinished(unit.id)
    playAudio(enAudio(unit, unit.chant ? unit.chant.audio : 'l1'))
  }, [unit])

  return (
    <div className="page done-page">
      <Chrome backTo={`/en/${unit.id}`} />

      <div className="badge">
        <img src={enSticker(unit)} alt={`${unit.title} 贴纸`} />
      </div>
      <h2>又学会一个单元</h2>
      <p>{enUnitLabel(unit)}《{unit.title}》的贴纸已经收进贴纸册了</p>

      <div className="done-actions">
        <button className="btn" onClick={() => go('/stickers')}>看贴纸册</button>
        <button className="btn ghost" onClick={() => go(`/en/${unit.id}`)}>再学一遍</button>
        <button className="btn ghost" onClick={() => go('/en')}>回英语角</button>
      </div>
    </div>
  )
}
