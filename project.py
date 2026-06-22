from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, func
from sqlalchemy.orm import declarative_base, relationship, Session

# Создаем базовый класс для моделей
Base = declarative_base()

# Описываем модель Author
class Author(Base):
    __tablename__ = 'authors'
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    birth_year = Column(Integer)
    
    # Связь с книгами
    books = relationship("Book", back_populates="author")
    
    def __repr__(self):
        return f"<Author(id={self.id}, name='{self.name}', birth_year={self.birth_year})>"

# Описываем модель Book
class Book(Base):
    __tablename__ = 'books'
    
    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    year = Column(Integer)
    author_id = Column(Integer, ForeignKey('authors.id'))
    
    # Связь с автором
    author = relationship("Author", back_populates="books")
    
    def __repr__(self):
        return f"<Book(id={self.id}, title='{self.title}', year={self.year}, author_id={self.author_id})>"

# Подключаемся к базе данных
engine = create_engine('sqlite:///library.db', echo=False)

# Выводим engine
print(engine)
print("=" * 50)

# Создаем таблицы
Base.metadata.create_all(engine)

# Работаем с базой данных
with Session(engine) as session:
    # Проверяем, есть ли уже данные
    if session.query(Author).count() == 0:
        # Добавляем 3 авторов
        author1 = Author(name="Довлатов", birth_year=1941)
        author2 = Author(name="Сэлинджер", birth_year=1919)
        author3 = Author(name="Антон Чехов", birth_year=1860)
        
        session.add_all([author1, author2, author3])
        session.commit()
        
        # Добавляем 5 книг
        book1 = Book(title="Иностранка", year=1985, author_id=author1.id)
        book2 = Book(title="Заповедник", year=1983, author_id=author1.id)
        book3 = Book(title="Над пропастью во ржи", year=1951, author_id=author2.id)
        book4 = Book(title="Остров Сахалин", year=1893, author_id=author3.id)
        book5 = Book(title="Вишневый сад", year=1904, author_id=author3.id)
        
        session.add_all([book1, book2, book3, book4, book5])
        session.commit()
        print("Добавлены 3 автора и 5 книг")
        print("=" * 50)
    
    # Выводим имена всех авторов
    print("Все авторы:")
    authors = session.query(Author).all()
    for author in authors:
        print(f"  - {author.name}")
    print("=" * 50)
    
    # Изменяем имя одного автора
    author_to_update = session.query(Author).first()
    old_name = author_to_update.name
    author_to_update.name = author_to_update.name + " (обновлен)"
    session.commit()
    print(f"Имя автора изменено: '{old_name}' -> '{author_to_update.name}'")
    print("=" * 50)
    
    # Удаляем одну книгу
    book_to_delete = session.query(Book).first()
    deleted_book_title = book_to_delete.title
    session.delete(book_to_delete)
    session.commit()
    print(f"Удалена книга: '{deleted_book_title}'")
    print("=" * 50)
    
    # Все книги, отсортированные по году (от новых к старым)
    print("Книги, отсортированные по году (от новых к старым):")
    books_sorted = session.query(Book).order_by(Book.year.desc()).all()
    for book in books_sorted:
        author = session.query(Author).filter(Author.id == book.author_id).first()
        print(f"  - {book.title} ({book.year}), автор: {author.name if author else 'Неизвестен'}")
    print("=" * 50)
    
    # Книги, изданные после 1950 года
    print("Книги, изданные после 1950 года:")
    books_after_1950 = session.query(Book).filter(Book.year > 1950).all()
    if books_after_1950:
        for book in books_after_1950:
            print(f"  - {book.title} ({book.year})")
    else:
        print("  Нет книг, изданных после 1950 года")
    print("=" * 50)
    
    # Автор по конкретному имени (ИЗМЕНЕНО!)
    print("Поиск автора по имени 'Сэлинджер':")
    specific_author = session.query(Author).filter(Author.name.like("%Сэлинджер%")).first()
    if specific_author:
        print(f"  Найден: {specific_author}")
    else:
        print("  Автор не найден")
    print("=" * 50)
    
    # Количество книг через func.count()
    books_count = session.query(func.count(Book.id)).scalar()
    print(f"Количество книг в базе: {books_count}")
    print("=" * 50)
    
    # Первые 3 книги в алфавитном порядке
    print("Первые 3 книги в алфавитном порядке:")
    books_alphabetical = session.query(Book).order_by(Book.title.asc()).limit(3).all()
    for book in books_alphabetical:
        print(f"  - {book.title}")
    print("=" * 50)

print("Программа завершена успешно")