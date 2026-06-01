const SORT_OPTIONS = [
  { value: "title-asc", label: "Заголовок А→Я" },
  { value: "title-desc", label: "Заголовок Я→А" },
  { value: "likes-desc", label: "Лайки ↓" },
  { value: "likes-asc", label: "Лайки ↑" },
  { value: "year-desc", label: "Год ↓" },
  { value: "year-asc", label: "Год ↑" },
];

export default function SortBar({ sortKey, onSortChange, total, filtered }) {
  return (
    <div className="sort-bar">
      <label>
        Сортировка
        <select value={sortKey} onChange={(e) => onSortChange(e.target.value)}>
          {SORT_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      </label>
      <p className="page-subtitle">
        Показано {filtered} из {total} пин(ов)
      </p>
    </div>
  );
}
