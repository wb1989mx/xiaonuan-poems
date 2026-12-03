import { useState } from 'react'
import type { EnUnit } from '../../types'
import { enAudio, enScene } from '../../content/en'
import { playAudio, stopAudio } from '../../lib/audio'
import { go } from '../../lib/router'
import { Chrome } from '../../components/Frame'

/** 听一听：一句一行，点哪句读哪句；也可以整段连着听 */
export function EnListen({ unit }: { unit: EnUnit }) {
  const [active, setActive] = useState<number | null>(null)
  const [zhOn, setZhOn] = useState(true)

  const playLine = (i: number) => {
    stopAudio()
    setActive(i)
    playAudio(enAudio(unit, unit.lines[i].audio), () => setActive(null))
  }

  const playAll = () => {
    stopAudio()
    setActive(-1)
    const run = (i: number) => {
      if (i >= unit.lines.length) {
        setActive(null)
        return
      }
      playAudio(enAudio(unit, unit.lines[i].audio), () => run(i + 1))
    }
    run(0)
  }

  return (
    <div className="page read-page">
      <div className="read-scene" style={{ backgroundImage: `url(${enScene(unit, 1)})`, opacity: 0.5 }} />
      <Chrome backTo={`/en/${unit.id}`} />

      <div className="read-sheet">
        <div className="page-title">
          <span className="t">听一听</span>
          <span className="s">点哪一句，读哪一句</span>
        </div>

        <div className="line-list en">
          {unit.lines.map((ln, i) => (
            <button
              key={i}
              className={`en-line-row ${active === i ? 'active' : ''}`}
              onClick={() => playLine(i)}
            >
              <span className="idx">{i + 1}</span>
              <span className="en-text">{ln.text}</span>
              {zhOn && <span className="en-zh-inline">{ln.zh}</span>}
            </button>
          ))}
        </div>

        <div className="read-foot">
          <button className={`btn ${active === -1 ? '' : 'ghost'}`} onClick={playAll}>
            {active === -1 ? '正在读…' : '整段听一遍'}
          </button>
          <button className="btn ghost" onClick={() => setZhOn(!zhOn)}>
            {zhOn ? '藏起中文' : '看看中文'}
          </button>
          <button className="btn ghost" onClick={() => go(`/en/${unit.id}/words`)}>
            认单词
          </button>
        </div>
      </div>
    </div>
  )
}
