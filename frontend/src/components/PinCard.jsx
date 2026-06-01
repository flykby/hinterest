import { memo } from "react";

function PinCard({ pin, boardTitle }) {
  return (
    <article className="pin-card">
      {pin.imageUrl ? (
        <img src={pin.imageUrl} alt={pin.title} loading="lazy" />
      ) : (
        <div className="pin-placeholder">{pin.title}</div>
      )}
      <h3>{pin.title}</h3>
      <p>{pin.description || "Без описания"}</p>
      {pin.tags?.length > 0 && (
        <p className="pin-tags">
          {pin.tags.map((tag) => (
            <span key={tag} className="tag-link">
              #{tag}
            </span>
          ))}
        </p>
      )}
      <small>
        {pin.author} · {boardTitle} · ♥ {pin.likes} · {pin.year}
      </small>
    </article>
  );
}

/** memo + key в родителе — меньше лишних перерисовок при сортировке. */
export default memo(PinCard);
