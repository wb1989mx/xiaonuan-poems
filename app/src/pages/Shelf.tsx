import { poems, sceneUrl } from '../content'
import { units } from '../content/en'
import { finishedCount, stickerCount, enFinishedCount, enStickerCount } from '../lib/progress'
import { go } from '../lib/router'
import { Chrome } from '../components/Frame'

/** 书架：两个房间。以后加科目，往这里再放一张卡 */
export function Shelf() {
  return (
    <div className="page shelf-page">
      <Chrome backTo="/" />
      <div className="shelf-head">
        <div className="lib-title">小暖的书房</div>
        <div className="lib-sub">今天想去哪一间？</div>
      </div>

      <div className="shelf-grid">
        <button className="shelf-card" onClick={() => go('/poem')}>
          <img src={sceneUrl(poems[0], 0)} alt="古诗" />
          <div className="shelf-mask" />
          <div className="shelf-text">
            <div className="shelf-tag">古诗</div>
            <div className="shelf-name">小暖的诗集</div>
            <div className="shelf-meta">{poems.length} 首 · 已读 {finishedCount()}</div>
          </div>
        </button>

        <button className="shelf-card en" onClick={() => go('/en')}>
          <div className="shelf-abc">
            <span>Aa</span>
            <span>Bb</span>
            <span>Cc</span>
          </div>
          <div className="shelf-mask en" />
          <div className="shelf-text">
            <div className="shelf-tag">英语</div>
            <div className="shelf-name">小暖的 ABC</div>
            <div className="shelf-meta">
              {units.length ? `${units.length} 单元 · 已学 ${enFinishedCount()}` : '第一单元马上来'}
            </div>
          </div>
        </button>
      </div>

      <div className="shelf-foot">
        <button className="shelf-sticker" onClick={() => go('/stickers')}>
          我的贴纸册 · {stickerCount() + enStickerCount()} 枚
        </button>
      </div>
    </div>
  )
}
