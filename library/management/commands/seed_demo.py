from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from library.models import Profile, Book

BOOKS = [
("Data Structures and Algorithms in Python", "Michael T. Goodrich", "9781118290279", "Computer Science", 2, "A practical guide to core data structures, algorithm design, and implementation.", "https://covers.openlibrary.org/b/isbn/9781118290279-L.jpg"),
("Introduction to Algorithms", "Thomas H. Cormen", "9780262046305", "Computer Science", 4, "The classic reference for algorithm analysis, design paradigms, and problem solving.", "https://covers.openlibrary.org/b/isbn/9780262046305-L.jpg"),
("Database System Concepts", "Abraham Silberschatz", "9780078022159", "Computer Science", 7, "Relational databases, SQL, transaction processing, and modern database systems.", "https://covers.openlibrary.org/b/isbn/9780078022159-L.jpg"),
("Pattern Recognition and Machine Learning", "Christopher M. Bishop", "9780387310732", "Data Science", 1, "A foundational reference for probabilistic machine learning and pattern recognition.", "https://covers.openlibrary.org/b/isbn/9780387310732-L.jpg"),
("The Elements of Statistical Learning", "Trevor Hastie, Robert Tibshirani & Jerome Friedman", "9780387848570", "Data Science", 2, "Statistical learning methods with theory, examples, and practical applications.", "https://covers.openlibrary.org/b/isbn/9780387848570-L.jpg"),
("Deep Learning", "Ian Goodfellow, Yoshua Bengio & Aaron Courville", "9780262035613", "Artificial Intelligence", 1, "A comprehensive textbook covering neural networks and deep learning foundations.", "https://covers.openlibrary.org/b/isbn/9780262035613-L.jpg"),
("Operating System Concepts", "Abraham Silberschatz", "9781119800361", "Computer Science", 10, "Core operating-system concepts, process management, memory, and file systems.", "https://covers.openlibrary.org/b/isbn/9781119800361-L.jpg"),
("Computer Networks", "Andrew S. Tanenbaum", "9780132126953", "Computer Science", 6, "Networking fundamentals, protocols, architecture, and distributed communication.", "https://covers.openlibrary.org/b/isbn/9780132126953-L.jpg"),
("Research Methodology", "C. R. Kothari", "9788120349767", "Research", 3, "A clear reference for research design, sampling, data collection, and analysis.", "https://covers.openlibrary.org/b/isbn/9788120349767-L.jpg"),
("Linear Algebra and Its Applications", "David C. Lay", "9780321982384", "Mathematics", 5, "Linear algebra concepts with applications and worked examples.", "https://covers.openlibrary.org/b/isbn/9780321982384-L.jpg"),
("Artificial Intelligence: A Modern Approach", "Stuart Russell & Peter Norvig", "9780134610993", "Artificial Intelligence", 4, "A broad introduction to intelligent agents, search, reasoning, and learning.", "https://covers.openlibrary.org/b/isbn/9780134610993-L.jpg"),
("Clean Code", "Robert C. Martin", "9780132350884", "Software Engineering", 8, "Principles and patterns for writing readable, maintainable software.", "https://covers.openlibrary.org/b/isbn/9780132350884-L.jpg"),
]
class Command(BaseCommand):
    help = "Create sample community accounts and academic book listings."
    def handle(self, *args, **options):
        demo, _ = User.objects.get_or_create(username="library_demo", defaults={"first_name":"Library", "last_name":"Curator", "email":"demo@example.com"})
        demo.set_password("LibraryDemo123!")
        demo.save()
        Profile.objects.get_or_create(user=demo, defaults={"bio":"Curator of the community's shared academic shelf.", "housing_block":"Cedar House"})
        for title, author, isbn, subject, edition, description, cover in BOOKS:
            Book.objects.get_or_create(title=title, author=author, defaults={
                "owner": demo, "isbn": isbn, "subject": subject, "edition": edition,
                "copies": 1, "status": Book.Status.AVAILABLE, "exchange_type": Book.ExchangeType.BOTH,
                "description": description, "cover_url": cover,
            })
        self.stdout.write(self.style.SUCCESS(f"Demo data ready: {Book.objects.count()} book listings."))
