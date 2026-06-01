export default function BoardSidebar({ boards, selectedBoard, onSelectBoard }) {
  return (
    <aside className="sidebar">
      <nav className="board-nav">
        <h2 className="board-nav__title">Доски</h2>
        <ul className="board-nav__list">
          <li className={selectedBoard === "" ? "selected" : ""}>
            <button type="button" className="link-button" onClick={() => onSelectBoard("")}>
              Все
            </button>
          </li>
          {Object.entries(boards).map(([slug, title]) => (
            <li key={slug} className={selectedBoard === slug ? "selected" : ""}>
              <button type="button" className="link-button" onClick={() => onSelectBoard(slug)}>
                {title}
              </button>
            </li>
          ))}
        </ul>
      </nav>
    </aside>
  );
}
