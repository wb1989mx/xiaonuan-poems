import { useState } from 'react'
import { poems, sceneUrl } from '../content'
import { isFinished, finishedCount } from '../lib/progress'
import { go } from '../lib/router'
import { Chrome } from '../components/Frame'

/** 诗库：一页十首，两行五列；超过十首出现翻页 */
const PAGE = 10

export function Library() {
  const [page, setPage] = useState(0)
  const pages = Math.ceil(poems.length / PAGE)
  const list = poems.slice(page * PAGE, page * PAGE + PAGE)

  return (
    <div className="page">
      <Chrome backTo="/" />
      <div className="lib-head" style={{ paddingTop: 60 }}>
        <div>
          <div className="lib-title">小暖的诗集</div>
          <div className="lib-sub">挑一首，点开就读</div>
        </div>
        <div className="lib-right">
          <div className="lib-sub">已读完 {finishedCount()} / {poems.length} 首</div>
          {pages > 1 && (
            <div className="lib-pager">
              <button
                className="pager-btn"
                aria-label="上一页"
                disabled={page === 0}
                onClick={() => setPage(page - 1)}
              >
                ‹
              </button>
              <span className="pager-num">{page + 1} / {pages}</span>
              <button
                className="pager-btn"
                aria-label="下一页"
                disabled={page === pages - 1}
                onClick={() => setPage(page + 1)}
              >
                ›
              </button>
            </div>
          )}
        </div>
      </div>

      <div className="lib-grid">
        {list.map((p) => (
          <button key={p.id} className="card" onClick={() => go(`/p/${p.id}`)}>
            <img src={sceneUrl(p, 0)} alt={p.title} />
            <div className="mask">
              <div className="num">{p.id} · {p.dynasty}</div>
              <div className="name">{p.title}</div>
            </div>
            {isFinished(p.id) && <div className="done">★</div>}
          </button>
        ))}
      </div>
    </div>
  )
}
