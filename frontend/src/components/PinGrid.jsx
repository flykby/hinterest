import PinCard from "./PinCard.jsx";

export default function PinGrid({ pins, boards }) {
  if (pins.length === 0) {
    return <p>Ничего не найдено.</p>;
  }

  return (
    <div className="pin-grid">
      {pins.map((pin) => (
        <PinCard key={pin.id} pin={pin} boardTitle={boards[pin.board] || pin.board} />
      ))}
    </div>
  );
}
