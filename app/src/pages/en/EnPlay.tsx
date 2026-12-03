import { useMemo, useState } from 'react'
import type { EnUnit } from '../../types'
import { enAudio, enWordImg } from '../../content/en'
import { playAudio, stopAudio } from '../../lib/audio'
import { go } from '../../lib/router'
import { Chrome } from '../../components/Frame'

/** 玩一玩：一关听音选图，一关图词配对；全部点击，不拖拽 */
export function EnPlay({ unit }: { unit: EnUnit }) {
  const [stage, setStage] = useState<'listen' | 'match'>('listen')

  /* ---------- 关一：听音选图 ---------- */
  const questions = useMemo(
    () =>
      unit.words.map((w, i) => ({
        word: w,
        options: [unit.words[i], unit.words[(i + 1) % unit.words.length], unit.words[(i + 2) % unit.words.length]],
      })),
    [unit],
  )
  const [q, setQ] = useState(0)
  const [picked, setPicked] = useState<string | null>(null)
  const [wrong, setWrong] = useState<string | null>(null)

  const ask = () => {
    const item = questions[q]
    stopAudio()
    playAudio(enAudio(unit, item.word.audio))
  }

  const choose = (word: string) => {
    const item = questions[q]
    if (word === item.word.word) {
      setPicked(word)
      playAudio(enAudio(unit, item.word.audio))
      window.setTimeout(() => {
        setPicked(null)
        if (q + 1 >= questions.length) setStage('match')
        else setQ(q + 1)
      }, 850)
    } else {
      setWrong(word)
      window.setTimeout(() => setWrong(null), 480)
    }
  }

  /* ---------- 关二：图词配对 ---------- */
  const pairs = useMemo(() => unit.words.slice(0, 4), [unit])
  const wordOrder = useMemo(() => [2, 0, 3, 1].filter((i) => i < pairs.length), [pairs])
  const [selImg, setSelImg] = useState<string | null>(null)
  const [matched, setMatched] = useState<string[]>([])
  const [badWord, setBadWord] = useState<string | null>(null)

  const pickWord = (word: string) => {
    if (!selImg || matched.includes(word)) return
    if (word === selImg) {
      const next = [...matched, word]
      setMatched(next)
      setSelImg(null)
      playAudio(enAudio(unit, unit.words.find((w) => w.word === word)!.audio))
      if (next.length === pairs.length) window.setTimeout(() => go(`/en/${unit.id}/done`), 700)
    } else {
      setBadWord(word)
      window.setTimeout(() => setBadWord(null), 480)
    }
  }

  return (
    <div className="page en-play-page">
      <Chrome backTo={`/en/${unit.id}`} />

      {stage === 'listen' ? (
        <>
          <div className="lib-head" style={{ paddingTop: 56 }}>
            <div>
              <div className="lib-title">听一听，选一选</div>
              <div className="lib-sub">第 {q + 1} / {questions.length} 题</div>
            </div>
            <button className="btn" onClick={ask}>
              再听一次
            </button>
          </div>

          <div className="en-choice-grid">
            {questions[q].options.map((w) => (
              <button
                key={w.word}
                className={`en-choice ${picked === w.word ? 'ok' : ''} ${wrong === w.word ? 'bad' : ''}`}
                onClick={() => choose(w.word)}
              >
                <img src={enWordImg(unit, w)} alt={w.word} />
              </button>
            ))}
          </div>

          <div className="read-foot">
            <button className="btn ghost" onClick={ask}>
              听单词
            </button>
          </div>
        </>
      ) : (
        <>
          <div className="lib-head" style={{ paddingTop: 56 }}>
            <div>
              <div className="lib-title">图和词，配一对</div>
              <div className="lib-sub">先点图，再点词</div>
            </div>
            <div className="lib-sub">已配 {matched.length} / {pairs.length}</div>
          </div>

          <div className="en-match">
            <div className="en-match-col">
              {pairs.map((w) => (
                <button
                  key={w.word}
                  className={`en-match-img ${selImg === w.word ? 'sel' : ''} ${matched.includes(w.word) ? 'done' : ''}`}
                  onClick={() => !matched.includes(w.word) && setSelImg(w.word)}
                >
                  <img src={enWordImg(unit, w)} alt={w.word} />
                </button>
              ))}
            </div>
            <div className="en-match-col">
              {wordOrder.map((i) => {
                const w = pairs[i]
                return (
                  <button
                    key={w.word}
                    className={`en-match-word ${matched.includes(w.word) ? 'done' : ''} ${badWord === w.word ? 'bad' : ''}`}
                    onClick={() => pickWord(w.word)}
                  >
                    {w.word}
                  </button>
                )
              })}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
