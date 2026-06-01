import { useState } from "react";
import { validatePinField, validatePinForm } from "../utils/validatePinForm.js";

const EMPTY = {
  title: "",
  description: "",
  author: "",
  board: "ideas",
  likes: "0",
  year: String(new Date().getFullYear()),
  imageUrl: "",
  tags: "",
};

function fieldClass(touched, error) {
  if (!touched) return "form-field";
  return error ? "form-field form-field--error" : "form-field form-field--ok";
}

export default function AddPinForm({ boards, onAdd }) {
  const [values, setValues] = useState(EMPTY);
  const [touched, setTouched] = useState({});
  const [errors, setErrors] = useState({});
  const [submitAttempted, setSubmitAttempted] = useState(false);

  function updateField(name, value) {
    setValues((prev) => ({ ...prev, [name]: value }));
    const message = validatePinField(name, value);
    setErrors((prev) => ({ ...prev, [name]: message }));
  }

  function handleBlur(name) {
    setTouched((prev) => ({ ...prev, [name]: true }));
    const message = validatePinField(name, values[name]);
    setErrors((prev) => ({ ...prev, [name]: message }));
  }

  function handleSubmit(event) {
    event.preventDefault();
    setSubmitAttempted(true);
    const nextErrors = validatePinForm(values);
    setErrors(nextErrors);
    setTouched({
      title: true,
      description: true,
      author: true,
      board: true,
      likes: true,
      year: true,
      imageUrl: true,
    });
    if (Object.keys(nextErrors).length > 0) return;

    onAdd({
      title: values.title.trim(),
      description: values.description.trim(),
      author: values.author.trim(),
      board: values.board,
      likes: Number(values.likes),
      year: Number(values.year),
      imageUrl: values.imageUrl.trim(),
      tags: values.tags
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean),
    });
    setValues(EMPTY);
    setTouched({});
    setErrors({});
    setSubmitAttempted(false);
  }

  const showError = (name) => (touched[name] || submitAttempted) && errors[name];

  return (
    <section className="form-panel add-pin-form">
      <h2 className="section-title">Добавить пин</h2>
      <form onSubmit={handleSubmit} noValidate>
        <div className={fieldClass(touched.title, errors.title)}>
          <label htmlFor="pin-title">Заголовок *</label>
          <input
            id="pin-title"
            value={values.title}
            onChange={(e) => updateField("title", e.target.value)}
            onBlur={() => handleBlur("title")}
            placeholder="Минимум 3 символа"
          />
          {showError("title") && <span className="form-error">{errors.title}</span>}
        </div>

        <div className={fieldClass(touched.description, errors.description)}>
          <label htmlFor="pin-desc">Описание</label>
          <textarea
            id="pin-desc"
            rows={3}
            value={values.description}
            onChange={(e) => updateField("description", e.target.value)}
            onBlur={() => handleBlur("description")}
          />
          {showError("description") && <span className="form-error">{errors.description}</span>}
        </div>

        <div className={fieldClass(touched.author, errors.author)}>
          <label htmlFor="pin-author">Автор *</label>
          <input
            id="pin-author"
            value={values.author}
            onChange={(e) => updateField("author", e.target.value)}
            onBlur={() => handleBlur("author")}
          />
          {showError("author") && <span className="form-error">{errors.author}</span>}
        </div>

        <div className={fieldClass(touched.board, errors.board)}>
          <label htmlFor="pin-board">Доска *</label>
          <select
            id="pin-board"
            value={values.board}
            onChange={(e) => updateField("board", e.target.value)}
            onBlur={() => handleBlur("board")}
          >
            {Object.entries(boards).map(([slug, title]) => (
              <option key={slug} value={slug}>
                {title}
              </option>
            ))}
          </select>
          {showError("board") && <span className="form-error">{errors.board}</span>}
        </div>

        <div className="form-row">
          <div className={fieldClass(touched.likes, errors.likes)}>
            <label htmlFor="pin-likes">Лайки</label>
            <input
              id="pin-likes"
              type="number"
              min="0"
              value={values.likes}
              onChange={(e) => updateField("likes", e.target.value)}
              onBlur={() => handleBlur("likes")}
            />
            {showError("likes") && <span className="form-error">{errors.likes}</span>}
          </div>

          <div className={fieldClass(touched.year, errors.year)}>
            <label htmlFor="pin-year">Год</label>
            <input
              id="pin-year"
              type="number"
              value={values.year}
              onChange={(e) => updateField("year", e.target.value)}
              onBlur={() => handleBlur("year")}
            />
            {showError("year") && <span className="form-error">{errors.year}</span>}
          </div>
        </div>

        <div className={fieldClass(touched.imageUrl, errors.imageUrl)}>
          <label htmlFor="pin-image">URL изображения</label>
          <input
            id="pin-image"
            type="url"
            value={values.imageUrl}
            onChange={(e) => updateField("imageUrl", e.target.value)}
            onBlur={() => handleBlur("imageUrl")}
            placeholder="https://..."
          />
          {showError("imageUrl") && <span className="form-error">{errors.imageUrl}</span>}
        </div>

        <div className="form-field">
          <label htmlFor="pin-tags">Теги (через запятую)</label>
          <input
            id="pin-tags"
            value={values.tags}
            onChange={(e) => setValues((prev) => ({ ...prev, tags: e.target.value }))}
            placeholder="дом, уют"
          />
        </div>

        <button type="submit" className="btn-primary">
          Добавить в ленту
        </button>
      </form>
    </section>
  );
}
