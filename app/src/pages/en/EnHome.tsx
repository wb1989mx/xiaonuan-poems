import { useState } from 'react'
import type { EnUnit } from '../../types'
import { enScene, enUnitLabel } from '../../content/en'
import { go } from '../../lib/router'
import { Chrome } from '../../components/Frame'

const ACTS = [
  { key: 'listen', glyph: '听', label: '听一听' },
  { key: 'chant', glyph: '唱', label: '唱一唱' },
  { key: 'words', glyph: '认', label: '认一认' },
  { key: 'play', glyph: '玩', label: '玩一玩' },
] as const

/** 单元主页：四圆钮与诗词同位置同尺寸，只把「讲」换成「唱」 */
export function EnHome({ unit }: { unit: EnUnit }) {
  const [tips, setTips] = useState(false)
  /* 4:3 场景与 1:1 场景的取景不同：方图那几单元把画面推近并靠左裁 */
  const square = unit.id >= 'E1U4'

  return (
    <div className="page" style={{ padding: 0 }}>
      <div className={`home en u-${unit.id.toLowerCase()} ${square ? 'sq' : ''}`} style={{ backgroundImage: `url(${enScene(unit, 0)})` }} />
      <Chrome backTo="/en" />

      <div className="home-inner">
        <div>
          <div className="en-unitno">{enUnitLabel(unit)}</div>
          <div className="home-title en">{unit.title}</div>
          <div className="home-meta">{unit.zhTitle}</div>
          <div className="home-lead en">
            <span className="lead-tag">先说一句</span>
            {unit.lead}
          </div>
        </div>

        <div className="home-actions">
          {ACTS.map((a) => (
            <button key={a.key} className={`act ${a.key}`} onClick={() => go(`/en/${unit.id}/${a.key}`)}>
              <span className="glyph">{a.glyph}</span>
              <span className="label">{a.label}</span>
            </button>
          ))}
        </div>
      </div>

      <button className="en-parent" onClick={() => setTips(true)}>
        家长
      </button>

      {tips && (
        <div className="en-tips-mask" onClick={() => setTips(false)}>
          <div className="en-tips" onClick={(e) => e.stopPropagation()}>
            <div className="en-tips-head">给家长的三句话</div>
            {unit.parentTips.map((t, i) => (
              <p key={i}>
                <span className="en-tips-no">{i + 1}</span>
                {t}
              </p>
            ))}
            <button className="btn ghost" onClick={() => setTips(false)}>
              知道了
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
