/**
 * Live search bar.
 * Author: Krisitan Jaksic (25253283) — individual submission 
 * 
 * A controlled input; the parent filters the expense list on every keystroke,
 * so results update in real time with no submit button or page reload.
 */
export default function SearchBar({ value, onChange }) {
  return (
    <div className="search-bar">
      <span className="search-icon" aria-hidden="true">
        ⌕
      </span>
      <input
        type="search"
        placeholder="Search by category or description…"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        aria-label="Search expenses"
      />
    </div>
  );
}
