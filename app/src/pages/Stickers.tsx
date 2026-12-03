import { useState } from 'react'
import { poems, stickerUrl } from '../content'
import { units, enSticker } from '../content/en'
import { hasSticker, stickerCount, enHasSticker, enStickerCount } from '../lib/progress'
import { Chrome } from '../components/Frame'

/** 贴纸册：古诗 / 英语两页，同一屏切换，不改动诗词原有排布 */
export function Stickers() {
  const [tab, setTab] = useState<'poem' | 'en'>('poem')
  const showEn = tab === 'en' && units.length > 0

  return (
    <div className="page">
      <Chrome backTo="/" />

      <div className="lib-head" style={{ paddingTop: 60 }}>
        <div>
          <div className="lib-title">贴纸册</div>
          <div className="lib-sub">读完一首、学完一单元，各收一枚</div>
        </div>
        <div className="lib-right">
          <div className="lib-sub">
            {showEn ? `英语 ${enStickerCount()} / ${units.length}` : `古诗 ${stickerCount()} / ${poems.length}`}
          </div>
          {units.length > 0 && (
            <div className="lib-pager">
              <button
                className={`pager-btn wide ${tab === 'poem' ? 'on' : ''}`}
                onClick={() => setTab('poem')}
              >
                古诗
              </button>
              <button
                className={`pager-btn wide ${tab === 'en' ? 'on' : ''}`}
                onClick={() => setTab('en')}
              >
                英语
              </button>
            </div>
          )}
        </div>
      </div>

      {showEn ? (
        <div className="sticker-grid en">
          {units.map((u) => (
            <div className="sticker-slot" key={u.id}>
              <div className={`disc ${enHasSticker(u.id) ? 'has' : ''}`}>
                {enHasSticker(u.id) ? <img src={enSticker(u)} alt={u.title} /> : '？'}
              </div>
              <div className="cap">{u.title}</div>
            </div>
          ))}
        </div>
      ) : (
        <div className="sticker-grid">
          {poems.map((p) => (
            <div className="sticker-slot" key={p.id}>
              <div className={`disc ${hasSticker(p.id) ? 'has' : ''}`}>
                {hasSticker(p.id) ? <img src={stickerUrl(p)} alt={p.title} /> : '？'}
              </div>
              <div className="cap">{p.title}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
