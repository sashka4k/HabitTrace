import json
import os
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

class HabitTrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("HabitTrace - Трекер привычек")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # Полный путь к файлу (в папке с программой)
        self.filename = os.path.join(os.path.dirname(__file__), "habits.json")
        
        # Если файла нет, создаем пустой
        self.habits = self.load_habits()
        
        self.setup_ui()
        self.refresh_list()
        
        # Привязываем сохранение при закрытии окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def load_habits(self):
        """Загружает привычки из файла"""
        try:
            if os.path.exists(self.filename):
                with open(self.filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    print(f"✅ Загружено {len(data)} привычек из {self.filename}")
                    return data
            else:
                print(f"📁 Файл {self.filename} не найден, создаю новый")
                return {}
        except Exception as e:
            print(f"❌ Ошибка загрузки: {e}")
            return {}
    
    def save_habits(self):
        """Сохраняет привычки в файл"""
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.habits, f, ensure_ascii=False, indent=2)
            print(f"💾 Сохранено {len(self.habits)} привычек в {self.filename}")
            return True
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные!\n{str(e)}")
            return False
    
    def on_closing(self):
        """Вызывается при закрытии окна"""
        if self.save_habits():
            print("👋 Программа закрыта, данные сохранены")
        self.root.destroy()
    
    def setup_ui(self):
        # Заголовок
        title_frame = tk.Frame(self.root, bg='#4CAF50', height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="📊 HabitTrace", font=('Arial', 20, 'bold'),
                bg='#4CAF50', fg='white').pack(pady=15)
        
        # Основная рамка
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Левая панель
        left_frame = tk.Frame(main_frame, bg='white', relief='raised', bd=1)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        tk.Label(left_frame, text="📋 Мои привычки", font=('Arial', 14, 'bold'),
                bg='white').pack(pady=10)
        
        list_frame = tk.Frame(left_frame, bg='white')
        list_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.habits_listbox = tk.Listbox(list_frame, font=('Arial', 11),
                                         yscrollcommand=scrollbar.set, height=15)
        self.habits_listbox.pack(fill='both', expand=True)
        scrollbar.config(command=self.habits_listbox.yview)
        self.habits_listbox.bind('<<ListboxSelect>>', self.on_habit_select)
        
        # Кнопки
        btn_frame = tk.Frame(left_frame, bg='white')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="➕ Добавить", command=self.add_habit,
                 bg='#4CAF50', fg='white', width=10).pack(side='left', padx=5)
        tk.Button(btn_frame, text="❌ Удалить", command=self.delete_habit,
                 bg='#f44336', fg='white', width=10).pack(side='left', padx=5)
        
        # Правая панель
        right_frame = tk.Frame(main_frame, bg='white', relief='raised', bd=1)
        right_frame.pack(side='right', fill='both', expand=True)
        
        # Информация
        info_frame = tk.Frame(right_frame, bg='white')
        info_frame.pack(fill='x', padx=15, pady=15)
        
        self.habit_title = tk.Label(info_frame, text="Выберите привычку",
                                   font=('Arial', 16, 'bold'), bg='white')
        self.habit_title.pack()
        
        self.streak_label = tk.Label(info_frame, text="", font=('Arial', 11),
                                    bg='white', fg='#666')
        self.streak_label.pack(pady=5)
        
        # Кнопки отметок
        actions_frame = tk.Frame(right_frame, bg='white')
        actions_frame.pack(pady=10)
        
        tk.Button(actions_frame, text="✅ Отметить сегодня", command=self.mark_today,
                 bg='#2196F3', fg='white', width=20, height=2).pack(pady=5)
        
        tk.Button(actions_frame, text="📅 Отметить за другую дату", command=self.mark_custom_date,
                 bg='#FF9800', fg='white', width=20, height=2).pack(pady=5)
        
        tk.Button(actions_frame, text="✖️ Снять отметку", command=self.unmark_date,
                 bg='#9E9E9E', fg='white', width=20, height=2).pack(pady=5)
        
        # Статистика
        stats_frame = tk.Frame(right_frame, bg='#f9f9f9', relief='sunken', bd=1)
        stats_frame.pack(fill='x', padx=15, pady=15)
        
        tk.Label(stats_frame, text="📊 Статистика", font=('Arial', 12, 'bold'),
                bg='#f9f9f9').pack(pady=5)
        
        self.stats_text = tk.Text(stats_frame, height=8, width=35,
                                  bg='#f9f9f9', font=('Arial', 10),
                                  relief='flat', wrap='word')
        self.stats_text.pack(padx=10, pady=5)
        
        # Информация о файле
        info_label = tk.Label(right_frame, text=f"Данные сохраняются в: {self.filename}",
                             font=('Arial', 8), bg='white', fg='gray')
        info_label.pack(pady=5)
    
    def get_streak(self, habit_name):
        """Подсчитывает текущую серию выполнения"""
        if habit_name not in self.habits:
            return 0
        
        dates = set(self.habits[habit_name].keys())
        if not dates:
            return 0
        
        today = datetime.now().date()
        streak = 0
        
        for i in range(365):
            check_date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            if check_date in dates:
                streak += 1
            else:
                break
        
        return streak
    
    def get_total_completed(self, habit_name, days=30):
        """Подсчитывает количество выполнений за последние N дней"""
        if habit_name not in self.habits:
            return 0
        
        today = datetime.now().date()
        total = 0
        
        for i in range(days):
            check_date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            if check_date in self.habits[habit_name]:
                total += 1
        
        return total
    
    def refresh_list(self):
        self.habits_listbox.delete(0, tk.END)
        for habit_name in sorted(self.habits.keys()):
            streak = self.get_streak(habit_name)
            today = datetime.now().strftime("%Y-%m-%d")
            done_today = "✓" if today in self.habits[habit_name] else "○"
            
            # Считаем отметки на будущие даты
            future_marks = 0
            today_date = datetime.now().date()
            for date_str in self.habits[habit_name].keys():
                try:
                    date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
                    if date_obj > today_date:
                        future_marks += 1
                except:
                    pass
            
            future_text = f" [+{future_marks}]" if future_marks > 0 else ""
            self.habits_listbox.insert(tk.END, f"{done_today} {habit_name} (серия: {streak}){future_text}")
    
    def on_habit_select(self, event):
        selection = self.habits_listbox.curselection()
        if selection:
            habit_text = self.habits_listbox.get(selection[0])
            habit_name = habit_text.split(" (серия:")[0].split(" ", 1)[1]
            if " [+" in habit_name:
                habit_name = habit_name.split(" [+")[0]
            self.current_habit = habit_name
            self.habit_title.config(text=habit_name)
            self.show_stats(habit_name)
    
    def show_stats(self, habit_name):
        if habit_name not in self.habits:
            return
        
        streak = self.get_streak(habit_name)
        total_marks = len(self.habits[habit_name])
        last_30_days = self.get_total_completed(habit_name, 30)
        
        today_date = datetime.now().date()
        future_marks = 0
        future_dates = []
        
        for date_str in self.habits[habit_name].keys():
            try:
                date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
                if date_obj > today_date:
                    future_marks += 1
                    future_dates.append(date_str)
            except:
                pass
        
        stats_text = f"""
📈 Текущая статистика:
• Текущая серия: {streak} дней
• Выполнено за 30 дней: {last_30_days}/30
• Всего отметок: {total_marks}
• Отметок на будущие даты: {future_marks}

📅 Последние отметки:
"""
        all_dates = sorted(self.habits[habit_name].keys(), reverse=True)[:5]
        for date in all_dates:
            date_obj = datetime.strptime(date, "%Y-%m-%d").date()
            if date_obj > today_date:
                stats_text += f"  - {date} 🔮 (будущее)\n"
            elif date_obj == today_date:
                stats_text += f"  - {date} ✅ (сегодня)\n"
            else:
                stats_text += f"  - {date} ✓\n"
        
        if future_dates:
            stats_text += f"\n⚠️ Будущие даты не влияют на текущую серию!"
        
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, stats_text)
        self.streak_label.config(text=f"🔥 Текущая серия: {streak} дней")
    
    def add_habit(self):
        name = simpledialog.askstring("Добавить привычку", "Введите название привычки:")
        if name and name not in self.habits:
            self.habits[name] = {}
            self.save_habits()  # Сохраняем сразу
            self.refresh_list()
            messagebox.showinfo("Успех", f"Привычка '{name}' добавлена!")
        elif name:
            messagebox.showwarning("Ошибка", f"Привычка '{name}' уже существует!")
    
    def delete_habit(self):
        if hasattr(self, 'current_habit'):
            if messagebox.askyesno("Подтверждение", f"Удалить привычку '{self.current_habit}'?"):
                del self.habits[self.current_habit]
                self.save_habits()  # Сохраняем сразу
                self.refresh_list()
                self.habit_title.config(text="Выберите привычку")
                self.stats_text.delete(1.0, tk.END)
                messagebox.showinfo("Успех", "Привычка удалена!")
    
    def mark_today(self):
        if hasattr(self, 'current_habit'):
            today = datetime.now().strftime("%Y-%m-%d")
            self.habits[self.current_habit][today] = True
            self.save_habits()  # Сохраняем сразу
            self.refresh_list()
            self.show_stats(self.current_habit)
            messagebox.showinfo("Успех", f"Отмечено выполнение '{self.current_habit}' за сегодня!")
        else:
            messagebox.showwarning("Ошибка", "Выберите привычку!")
    
    def mark_custom_date(self):
        if hasattr(self, 'current_habit'):
            date = simpledialog.askstring("Дата", "Введите дату (ГГГГ-ММ-ДД):\n\nПримечание: будущие даты не влияют на текущую серию")
            if date:
                try:
                    datetime.strptime(date, "%Y-%m-%d")
                    self.habits[self.current_habit][date] = True
                    self.save_habits()  # Сохраняем сразу
                    self.refresh_list()
                    self.show_stats(self.current_habit)
                    messagebox.showinfo("Успех", f"Отмечено выполнение за {date}!")
                except:
                    messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД")
        else:
            messagebox.showwarning("Ошибка", "Выберите привычку!")
    
    def unmark_date(self):
        if hasattr(self, 'current_habit'):
            date = simpledialog.askstring("Дата", "Введите дату (ГГГГ-ММ-ДД) для снятия отметки:")
            if date and date in self.habits[self.current_habit]:
                del self.habits[self.current_habit][date]
                self.save_habits()  # Сохраняем сразу
                self.refresh_list()
                self.show_stats(self.current_habit)
                messagebox.showinfo("Успех", f"Отметка за {date} снята!")
            elif date:
                messagebox.showwarning("Ошибка", f"За {date} нет отметки!")

if __name__ == "__main__":
    root = tk.Tk()
    app = HabitTrackerGUI(root)
    root.mainloop()