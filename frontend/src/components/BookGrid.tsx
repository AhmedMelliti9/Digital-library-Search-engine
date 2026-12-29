import BookCard from "@/components/BookCard";
import type { Book } from "@/types/book";

type GridBook = Book & { relevanceScore?: number };

interface BookGridProps {
  books: GridBook[];
  showScore?: boolean;
}

export default function BookGrid({ books, showScore = false }: BookGridProps) {
  return (
    <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
      {books.map((book) => (
        <BookCard
          key={book.id}
          book={book}
          score={showScore ? book.relevanceScore : undefined}
        />
      ))}
    </div>
  );
}
