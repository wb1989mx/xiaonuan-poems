import { units, enScene, enUnitLabel } from '../../content/en'
import { enIsFinished, enFinishedCount } from '../../lib/progress'
import { go } from '../../lib/router'
import { Chrome } from '../../components/Frame'

/** 英语单元库：一年级上册，人教新起点。一屏六单元 */
export function EnLibrary() {
  return (
    <div className="page">
      <Chrome backTo="/" />
      <div className="lib-head" style={{ paddingTop: 60 }}>
        <div>
          <div className="lib-title">小暖的 ABC</div>
          <div className="lib-sub">人教新起点 · 一年级上册</div>
        </div>
        <div className="lib-right">
          {units.length > 0 && (
            <div className="lib-sub">已学完 {enFinishedCount()} / {units.length} 单元</div>
          )}
        </div>
      </div>

      {units.length === 0 ? (
        <div className="en-empty">
          <div className="en-empty-mark">Aa</div>
          <div className="en-empty-text">英语角还在布置，第一单元马上来</div>
        </div>
      ) : (
        <div className={`en-grid ${units.length > 6 ? 'seven' : ''}`}>
          {units.map((u) => (
            <button key={u.id} className="en-card" onClick={() => go(`/en/${u.id}`)}>
              <img className="en-thumb" src={enScene(u, 0)} alt={u.title} />
              <div className="en-card-body">
                <div className="en-no">{enUnitLabel(u)}</div>
                <div className="en-title">{u.title}</div>
                <div className="en-zh">{u.zhTitle}</div>
                <div className="en-words">{u.words.length} 个词</div>
              </div>
              {enIsFinished(u.id) && <div className="done">★</div>}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
