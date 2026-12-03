import { useState } from 'react'
import type { EnUnit } from '../../types'
import { enAudio, enScene } from '../../content/en'
import { playAudio, stopAudio } from '../../lib/audio'
import { go } from '../../lib/router'
import { Chrome } from '../../components/Frame'

/** 唱一唱：教材歌谣，一句一行，四个节拍点跟着呼吸 */
export function EnChant({ unit }: { unit: EnUnit }) {
  const [active, setActive] = useState<number | null>(null)
  const chant = unit.chant

  if (!chant) {
    return (
      <div className="page" style={{ alignItems: 'center', justifyContent: 'center' }}>
        <Chrome backTo={`/en/${unit.id}`} />
        <div className="lib-sub">这一单元没有歌谣</div>
      </div>
    )
  }

  const playPhrase = (i: number) => {
    stopAudio()
    setActive(i)
    playAudio(enAudio(unit, `c${i + 1}`), () => setActive(null))
  }

  const playFull = () => {
    stopAudio()
    setActive(-1)
    playAudio(enAudio(unit, chant.audio), () => setActive(null))
  }

  return (
    <div className="page en-chant-page">
      <div className="read-scene" style={{ backgroundImage: `url(${enScene(unit, 2)})`, opacity: 0.42 }} />
      <Chrome backTo={`/en/${unit.id}`} />

      <div className="en-chant-sheet">
        <div className="page-title">
          <span className="t">唱一唱</span>
          <span className="s">跟着节拍，一句一句唱</span>
        </div>

        <div className={`en-beats ${active === -1 ? 'on' : ''}`}>
          <span /><span /><span /><span />
        </div>

        <div className={`en-chant-lines ${chant.lines.some((l) => l.length > 26) ? 'dense' : ''}`}>
          {chant.lines.map((line, i) => (
            <button
              key={i}
              className={`en-chant-row ${active === i ? 'active' : ''}`}
              onClick={() => playPhrase(i)}
            >
              {line}
            </button>
          ))}
        </div>

        <div className="read-foot">
          <button className={`btn ${active === -1 ? '' : 'ghost'}`} onClick={playFull}>
            {active === -1 ? '正在唱…' : '整首唱一遍'}
          </button>
          <button className="btn ghost" onClick={() => go(`/en/${unit.id}/play`)}>
            去玩一玩
          </button>
        </div>
      </div>
    </div>
  )
}
