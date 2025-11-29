import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
import os
from datetime import datetime


class SmartNotesApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Умные заметки")
        self.root.geometry("1000x700")
        self.root.configure(bg="#f5f5f5")

        # Данные приложения
        self.notes = {}
        self.current_note_id = None
        self.all_tags = set()
        self.data_file = "smart_notes_data.json"

        # Создание интерфейса
        self.create_widgets()

        # Загрузка данных
        self.load_data()

    def create_widgets(self):
        """Создание интерфейса по дизайну"""
        # Заголовок
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        header_frame.pack_propagate(False)

        title_label = tk.Label(header_frame, text="Умные заметки",
                               font=("Arial", 24, "bold"),
                               fg="white", bg="#2c3e50")
        title_label.pack(pady=20)

        subtitle_label = tk.Label(header_frame,
                                  text="Это самое лучшее приложение для заметок в мире!",
                                  font=("Arial", 12),
                                  fg="#ecf0f1", bg="#2c3e50")
        subtitle_label.pack()

        # Основной контент
        main_frame = tk.Frame(self.root, bg="#f5f5f5")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Левая колонка - Список заметок
        left_frame = tk.LabelFrame(main_frame, text="📝 Список заметок",
                                   font=("Arial", 12, "bold"),
                                   bg="white", fg="#2c3e50", padx=10, pady=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        # Список заметок
        notes_list_frame = tk.Frame(left_frame, bg="white")
        notes_list_frame.pack(fill=tk.BOTH, expand=True)

        self.notes_listbox = tk.Listbox(notes_list_frame,
                                        font=("Arial", 11),
                                        selectbackground="#3498db",
                                        selectforeground="white")
        self.notes_listbox.pack(fill=tk.BOTH, expand=True)
        self.notes_listbox.bind('<<ListboxSelect>>', self.show_note_details)

        # Кнопки управления заметками
        notes_buttons_frame = tk.Frame(left_frame, bg="white")
        notes_buttons_frame.pack(fill=tk.X, pady=10)

        tk.Button(notes_buttons_frame, text="✅ Создать заметку",
                  font=("Arial", 10, "bold"),
                  bg="#27ae60", fg="white",
                  command=self.add_note).pack(fill=tk.X, pady=2)

        tk.Button(notes_buttons_frame, text="🗑️ Удалить заметку",
                  font=("Arial", 10, "bold"),
                  bg="#e74c3c", fg="white",
                  command=self.delete_note).pack(fill=tk.X, pady=2)

        tk.Button(notes_buttons_frame, text="💾 Сохранить заметку",
                  font=("Arial", 10, "bold"),
                  bg="#2980b9", fg="white",
                  command=self.save_note).pack(fill=tk.X, pady=2)

        # Центральная колонка - Редактор заметки
        center_frame = tk.LabelFrame(main_frame, text="📄 Редактор заметки",
                                     font=("Arial", 12, "bold"),
                                     bg="white", fg="#2c3e50", padx=10, pady=10)
        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        # Поле заголовка
        tk.Label(center_frame, text="Заголовок:",
                 font=("Arial", 11, "bold"), bg="white").pack(anchor=tk.W)
        self.title_entry = tk.Entry(center_frame, font=("Arial", 12))
        self.title_entry.pack(fill=tk.X, pady=5)

        # Поле текста заметки
        tk.Label(center_frame, text="Текст заметки:",
                 font=("Arial", 11, "bold"), bg="white").pack(anchor=tk.W)

        text_frame = tk.Frame(center_frame, bg="white")
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.content_text = scrolledtext.ScrolledText(text_frame,
                                                      wrap=tk.WORD,
                                                      font=("Arial", 11),
                                                      padx=10, pady=10)
        self.content_text.pack(fill=tk.BOTH, expand=True)

        # Правая колонка - Теги
        right_frame = tk.LabelFrame(main_frame, text="🏷️ Список тегов",
                                    font=("Arial", 12, "bold"),
                                    bg="white", fg="#2c3e50", padx=10, pady=10)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # Поле ввода тега
        tk.Label(right_frame, text="Введите тег...",
                 font=("Arial", 10), bg="white", fg="#7f8c8d").pack(anchor=tk.W)

        tag_input_frame = tk.Frame(right_frame, bg="white")
        tag_input_frame.pack(fill=tk.X, pady=5)

        self.tag_entry = tk.Entry(tag_input_frame, font=("Arial", 11))
        self.tag_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.tag_entry.bind("<Return>", lambda e: self.add_tag_to_note())

        # Список тегов текущей заметки
        tags_frame = tk.Frame(right_frame, bg="white")
        tags_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.tags_listbox = tk.Listbox(tags_frame, font=("Arial", 10))
        self.tags_listbox.pack(fill=tk.BOTH, expand=True)

        # Кнопки управления тегами
        tag_buttons_frame = tk.Frame(right_frame, bg="white")
        tag_buttons_frame.pack(fill=tk.X, pady=10)

        tk.Button(tag_buttons_frame, text="➕ Добавить к заметке",
                  font=("Arial", 10, "bold"),
                  bg="#9b59b6", fg="white",
                  command=self.add_tag_to_note).pack(fill=tk.X, pady=2)

        tk.Button(tag_buttons_frame, text="➖ Открепить от заметки",
                  font=("Arial", 10, "bold"),
                  bg="#e67e22", fg="white",
                  command=self.remove_tag_from_note).pack(fill=tk.X, pady=2)

        tk.Button(tag_buttons_frame, text="🔍 Искать заметки по тегу",
                  font=("Arial", 10, "bold"),
                  bg="#34495e", fg="white",
                  command=self.search_by_tag).pack(fill=tk.X, pady=2)

        # Кнопка сброса поиска
        tk.Button(tag_buttons_frame, text="🔄 Показать все заметки",
                  font=("Arial", 10, "bold"),
                  bg="#95a5a6", fg="white",
                  command=self.show_all_notes).pack(fill=tk.X, pady=2)

        # Статус бар
        self.status_var = tk.StringVar()
        self.status_var.set("Готов к работе")
        status_bar = tk.Label(self.root, textvariable=self.status_var,
                              relief=tk.SUNKEN, anchor=tk.W,
                              font=("Arial", 10), bg="#ecf0f1")
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def create_initial_data(self):
        """Создание начальных данных"""
        welcome_note = {
            "title": "Добро пожаловать в Умные заметки! 🎉",
            "content": """Это самое лучшее приложение для заметок в мире!

✨ Возможности:

• 📝 Создание красивых заметок
• 🏷️ Организация с помощью тегов
• 🔍 Умный поиск по тегам
• 💾 Автоматическое сохранение
• 🎨 Приятный интерфейс

Начните создавать свои заметки прямо сейчас!""",
            "tags": ["инструкция", "добро пожаловать"],
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "modified": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        note_id = "welcome_001"
        self.notes[note_id] = welcome_note
        self.all_tags.update(welcome_note["tags"])

    def load_data(self):
        """Загрузка данных из файла"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.notes = data.get('notes', {})
                    self.all_tags = set(data.get('all_tags', []))
            else:
                self.create_initial_data()
                self.save_data()

            self.update_notes_list()
            self.status_var.set(f"Загружено {len(self.notes)} заметок, {len(self.all_tags)} тегов")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {str(e)}")
            self.create_initial_data()
            self.update_notes_list()

    def save_data(self):
        """Сохранение данных в файл"""
        try:
            data = {
                'notes': self.notes,
                'all_tags': list(self.all_tags)
            }
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {str(e)}")
            return False

    def add_note(self):
        """Создание новой заметки"""
        new_note = {
            "title": "Новая заметка",
            "content": "",
            "tags": [],
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "modified": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        note_id = f"note_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.notes[note_id] = new_note

        if self.save_data():
            self.update_notes_list()
            self.notes_listbox.selection_clear(0, tk.END)
            self.notes_listbox.selection_set(tk.END)
            self.show_note_details()
            self.title_entry.focus_set()
            self.status_var.set("Создана новая заметка")

    def delete_note(self):
        """Удаление выбранной заметки"""
        if not self.current_note_id:
            messagebox.showwarning("Предупреждение", "Выберите заметку для удаления")
            return

        note_title = self.notes[self.current_note_id]["title"]
        result = messagebox.askyesno("Подтверждение",
                                     f"Удалить заметку '{note_title}'?")

        if result:
            # Удаляем теги заметки из общего списка если они больше не используются
            note_tags = set(self.notes[self.current_note_id]["tags"])
            for tag in note_tags:
                if not any(tag in note["tags"] for note_id, note in self.notes.items()
                           if note_id != self.current_note_id):
                    self.all_tags.discard(tag)

            del self.notes[self.current_note_id]
            self.current_note_id = None

            if self.save_data():
                self.update_notes_list()
                self.clear_editor()
                self.status_var.set("Заметка удалена")

    def save_note(self):
        """Сохранение текущей заметки"""
        if not self.current_note_id:
            messagebox.showwarning("Предупреждение", "Не выбрана заметка для сохранения")
            return

        title = self.title_entry.get().strip()
        content = self.content_text.get("1.0", tk.END).strip()

        if not title:
            messagebox.showwarning("Предупреждение", "Заголовок не может быть пустым")
            return

        self.notes[self.current_note_id]["title"] = title
        self.notes[self.current_note_id]["content"] = content
        self.notes[self.current_note_id]["modified"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if self.save_data():
            self.update_notes_list()
            self.status_var.set("Заметка сохранена")

    def add_tag_to_note(self):
        """Добавление тега к текущей заметке"""
        if not self.current_note_id:
            messagebox.showwarning("Предупреждение", "Выберите заметку для добавления тега")
            return

        tag = self.tag_entry.get().strip()
        if not tag:
            messagebox.showwarning("Предупреждение", "Введите тег")
            return

        if tag not in self.notes[self.current_note_id]["tags"]:
            self.notes[self.current_note_id]["tags"].append(tag)
            self.all_tags.add(tag)

            if self.save_data():
                self.update_tags_list()
                self.tag_entry.delete(0, tk.END)
                self.status_var.set(f"Добавлен тег: {tag}")

    def remove_tag_from_note(self):
        """Удаление тега из текущей заметки"""
        if not self.current_note_id:
            messagebox.showwarning("Предупреждение", "Выберите заметку")
            return

        selection = self.tags_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите тег для удаления")
            return

        tag = self.tags_listbox.get(selection[0])
        if tag in self.notes[self.current_note_id]["tags"]:
            self.notes[self.current_note_id]["tags"].remove(tag)

            # Удаляем тег из общего списка если он больше не используется
            if not any(tag in note["tags"] for note in self.notes.values()):
                self.all_tags.discard(tag)

            if self.save_data():
                self.update_tags_list()
                self.status_var.set(f"Удален тег: {tag}")

    def search_by_tag(self):
        """Поиск заметок по тегу"""
        tag = self.tag_entry.get().strip()
        if not tag:
            messagebox.showwarning("Предупреждение", "Введите тег для поиска")
            return

        found_notes = []
        for note_id, note in self.notes.items():
            if tag in note["tags"]:
                found_notes.append((note_id, note))

        if found_notes:
            self.notes_listbox.delete(0, tk.END)
            for note_id, note in found_notes:
                title = note["title"]
                if len(title) > 40:
                    title = title[:37] + "..."
                self.notes_listbox.insert(tk.END, title)
            self.status_var.set(f"Найдено {len(found_notes)} заметок с тегом '{tag}'")
        else:
            messagebox.showinfo("Результат", f"Заметок с тегом '{tag}' не найдено")

    def show_all_notes(self):
        """Показать все заметки"""
        self.update_notes_list()
        self.status_var.set("Показаны все заметки")

    def show_note_details(self, event=None):
        """Показать детали выбранной заметки"""
        selection = self.notes_listbox.curselection()
        if selection:
            index = selection[0]
            self.current_note_id = list(self.notes.keys())[index]
            note = self.notes[self.current_note_id]

            self.title_entry.delete(0, tk.END)
            self.title_entry.insert(0, note["title"])

            self.content_text.delete("1.0", tk.END)
            self.content_text.insert("1.0", note["content"])

            self.update_tags_list()

            self.status_var.set(f"Выбрана заметка: {note['title']}")

    def update_notes_list(self):
        """Обновление списка заметок"""
        self.notes_listbox.delete(0, tk.END)
        for note_id, note in self.notes.items():
            title = note["title"]
            # Добавляем иконку если есть теги
            if note["tags"]:
                title = f"🏷️ {title}"
            if len(title) > 40:
                title = title[:37] + "..."
            self.notes_listbox.insert(tk.END, title)

    def update_tags_list(self):
        """Обновление списка тегов"""
        self.tags_listbox.delete(0, tk.END)
        if self.current_note_id:
            for tag in self.notes[self.current_note_id]["tags"]:
                self.tags_listbox.insert(tk.END, tag)

    def clear_editor(self):
        """Очистка редактора"""
        self.title_entry.delete(0, tk.END)
        self.content_text.delete("1.0", tk.END)
        self.tags_listbox.delete(0, tk.END)
        self.tag_entry.delete(0, tk.END)


def main():
    root = tk.Tk()
    app = SmartNotesApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()