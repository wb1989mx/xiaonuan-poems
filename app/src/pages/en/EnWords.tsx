import { useState } from 'react'
import type { EnUnit } from '../../types'
import { enAudio, enWordImg, enUnitLabel } from '../../content/en'
import { playAudio, stopAudio } from '../../lib/audio'
import { go } from '../../lib/router'
import { Chrome } from '../../components/Frame'

/** 认一认：词卡 3 列，点卡读词，首字母亮一下 */
export function EnWords({ unit }: { unit: EnUnit }) {
  const [active, setActive] = useState<number | null>(null)
  const [zhOn, setZhOn] = useState(true)

  const playWord = (i: number) => {
    stopAudio()
    setActive(i)
    playAudio(enAudio(unit, unit.words[i].audio), () => setActive(null))
  }

  const playAll = () => {
    stopAudio()
    const run = (i: number) => {
      if (i >= unit.words.length) {
        setActive(null)
        return
      }
      setActive(i)
      playAudio(enAudio(unit, unit.words[i].audio), () => {
        window.setTimeout(() => run(i + 1), 500)
      })
    }
    run(0)
  }

  return (
    <div className="page en-words-page">
      <Chrome backTo={`/en/${unit.id}`} />

      <div className="lib-head" style={{ paddingTop: 56 }}>
        <div>
          <div className="lib-title">认一认</div>
          <div className="lib-sub">点一张卡，读一个词</div>
        </div>
        <div className="lib-right">
          <div className="lib-sub">{enUnitLabel(unit)} · {unit.title}</div>
        </div>
      </div>

      <div className={`en-word-grid ${unit.words.length === 4 ? 'four' : ''} ${unit.words.length > 6 ? 'many' : ''}`}>
        {unit.words.map((w, i) => (
          <button
            key={w.word}
            className={`en-word-card ${active === i ? 'active' : ''}`}
            onClick={() => playWord(i)}
          >
            <img src={enWordImg(unit, w)} alt={w.word} />
            <div className="en-word">
              <span className="cap">{w.word.slice(0, 1)}</span>
              {w.word.slice(1)}
            </div>
            <div className="en-ipa">{w.ipa}</div>
            {zhOn && <div className="en-zh">{w.zh}</div>}
          </button>
        ))}
      </div>

      <div className="read-foot">
        <button className="btn" onClick={playAll}>
          全部听一遍
        </button>
        <button className="btn ghost" onClick={() => setZhOn(!zhOn)}>
          {zhOn ? '藏起中文' : '看看中文'}
        </button>
        <button className="btn ghost" onClick={() => go(`/en/${unit.id}/play`)}>
          去玩一玩
        </button>
      </div>
    </div>
  )
}
