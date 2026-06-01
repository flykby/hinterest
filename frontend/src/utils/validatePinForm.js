const URL_PATTERN = /^https?:\/\/.+/i;

export function validatePinField(name, value) {
  const trimmed = typeof value === "string" ? value.trim() : value;

  switch (name) {
    case "title":
      if (!trimmed) return "Укажите заголовок";
      if (trimmed.length < 3) return "Минимум 3 символа";
      if (trimmed.length > 120) return "Слишком длинный заголовок";
      return "";
    case "description":
      if (trimmed.length > 200) return "Описание не длиннее 200 символов";
      return "";
    case "author":
      if (!trimmed) return "Укажите автора";
      if (trimmed.length < 2) return "Минимум 2 символа";
      return "";
    case "board":
      if (!trimmed) return "Выберите доску";
      return "";
    case "likes": {
      const num = Number(trimmed);
      if (Number.isNaN(num)) return "Введите число";
      if (num < 0) return "Не может быть отрицательным";
      if (num > 9999) return "Слишком большое значение";
      return "";
    }
    case "year": {
      const num = Number(trimmed);
      const current = new Date().getFullYear();
      if (Number.isNaN(num)) return "Введите год";
      if (num < 2000 || num > current) return `Год от 2000 до ${current}`;
      return "";
    }
    case "imageUrl":
      if (trimmed && !URL_PATTERN.test(trimmed)) return "Некорректный URL (http:// или https://)";
      return "";
    default:
      return "";
  }
}

export function validatePinForm(values) {
  const fields = ["title", "description", "author", "board", "likes", "year", "imageUrl"];
  const errors = {};
  for (const field of fields) {
    const message = validatePinField(field, values[field] ?? "");
    if (message) errors[field] = message;
  }
  return errors;
}
