import { useMemo, useState } from "react";
import AddPinForm from "./components/AddPinForm.jsx";
import BoardSidebar from "./components/BoardSidebar.jsx";
import Header from "./components/Header.jsx";
import PinGrid from "./components/PinGrid.jsx";
import SortBar from "./components/SortBar.jsx";
import { BOARDS, INITIAL_PINS } from "./data/demoPins.js";

function sortPins(pins, sortKey) {
  const [field, direction] = sortKey.split("-");
  const sorted = [...pins].sort((a, b) => {
    const av = a[field];
    const bv = b[field];
    if (typeof av === "string") {
      return av.localeCompare(bv, "ru");
    }
    return av - bv;
  });
  return direction === "desc" ? sorted.reverse() : sorted;
}

export default function App() {
  const [pins, setPins] = useState(INITIAL_PINS);
  const [selectedBoard, setSelectedBoard] = useState("");
  const [sortKey, setSortKey] = useState("likes-desc");
  const [nextId, setNextId] = useState(INITIAL_PINS.length + 1);

  const filteredPins = useMemo(() => {
    const list = selectedBoard ? pins.filter((p) => p.board === selectedBoard) : pins;
    return sortPins(list, sortKey);
  }, [pins, selectedBoard, sortKey]);

  function handleAddPin(data) {
    setPins((prev) => [{ id: nextId, ...data }, ...prev]);
    setNextId((id) => id + 1);
  }

  return (
    <>
      <Header />
      <div className="layout">
        <BoardSidebar boards={BOARDS} selectedBoard={selectedBoard} onSelectBoard={setSelectedBoard} />
        <main className="main-content">
          <h1 className="page-title">Лента пинов</h1>
          <p className="page-subtitle">Лабораторная 13 — React-компоненты, сортировка, форма с валидацией</p>

          <AddPinForm boards={BOARDS} onAdd={handleAddPin} />

          <SortBar
            sortKey={sortKey}
            onSortChange={setSortKey}
            total={pins.length}
            filtered={filteredPins.length}
          />

          <PinGrid pins={filteredPins} boards={BOARDS} />
        </main>
      </div>
      <footer className="site-footer">
        <small>Учебный проект — WEB-программирование · React без Django</small>
      </footer>
    </>
  );
}
