from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils.text import slugify
from blog.models import Category, Post
from faker import Faker
import random


class Command(BaseCommand):
    help = 'Create sample blog data with professional posts'

    PROFESSIONAL_BLOG_TOPICS = {
        'Technology': [
            'The Future of Artificial Intelligence in 2024',
            'Quantum Computing: A Game Changer',
            'Blockchain Technology Explained',
            'Edge Computing and IoT Revolution',
            '5G Networks: What\'s Next?',
            'Cybersecurity Best Practices for 2024',
        ],
        'Programming': [
            'Python Tips and Tricks for Developers',
            'JavaScript: Modern Patterns and Practices',
            'Rust Programming: A Deep Dive',
            'Go vs Python: Which Should You Learn?',
            'C++ in 2024: Modern Features Explained',
            'TypeScript: Scaling JavaScript Applications',
        ],
        'Web Development': [
            'Building Scalable Web Applications',
            'Performance Optimization Techniques',
            'Web3 and the Future of the Internet',
            'React Hooks: Advanced Patterns',
            'CSS Grid vs Flexbox: When to Use Each',
            'Headless CMS: The Future of Content',
        ],
        'Mobile Apps': [
            'Flutter vs React Native: 2024 Comparison',
            'Building iOS Apps with SwiftUI',
            'Android Development: Jetpack Compose',
            'Cross-Platform Mobile Development',
            'App Performance Optimization',
            'Mobile Security: Protecting User Data',
        ],
        'Data Science': [
            'Machine Learning Model Evaluation',
            'Big Data Processing with Apache Spark',
            'Data Visualization Best Practices',
            'Time Series Forecasting Techniques',
            'Natural Language Processing Advances',
            'Computer Vision Applications',
        ],
        'Machine Learning': [
            'Deep Learning for Beginners',
            'Neural Networks Explained',
            'Transfer Learning in Practice',
            'Reinforcement Learning Fundamentals',
            'GANs: Generative Adversarial Networks',
            'MLOps: The Future of ML',
        ],
        'DevOps': [
            'Kubernetes: Container Orchestration',
            'Docker Best Practices',
            'CI/CD Pipeline Optimization',
            'Infrastructure as Code',
            'Monitoring and Logging Strategies',
            'GitOps: A Modern Approach',
        ],
        'Cloud Computing': [
            'AWS vs Azure vs Google Cloud',
            'Serverless Architecture Benefits',
            'Cloud Cost Optimization',
            'Microservices on Cloud',
            'Database Choices in Cloud',
            'Multi-Cloud Strategy',
        ],
        'Cybersecurity': [
            'Zero Trust Security Model',
            'Penetration Testing Basics',
            'Secure Coding Practices',
            'API Security Guide',
            'Threat Detection and Response',
            'Compliance and Regulations',
        ],
        'UI/UX Design': [
            'Design Systems: Building at Scale',
            'Mobile-First Design Principles',
            'Accessibility in Web Design',
            'Color Psychology in UX',
            'Animation and Micro-interactions',
            'User Research Methods',
        ],
    }

    def add_arguments(self, parser):
        parser.add_argument(
            '--posts',
            type=int,
            default=50,
            help='Number of posts to create'
        )
        parser.add_argument(
            '--users',
            type=int,
            default=8,
            help='Number of authors to create'
        )

    def handle(self, *args, **options):
        fake = Faker()
        num_posts = options['posts']
        num_users = options['users']

        # Create or get admin user
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('✓ Created admin user (admin/admin123)'))
        else:
            self.stdout.write(self.style.SUCCESS('✓ Using existing admin user'))

        # Create sample users/authors
        users = list(User.objects.all())
        
        for i in range(num_users):
            username = f'author{i+1}'
            if not User.objects.filter(username=username).exists():
                first_name = fake.first_name()
                last_name = fake.last_name()
                user = User.objects.create_user(
                    username=username,
                    email=f'{username}@example.com',
                    first_name=first_name,
                    last_name=last_name
                )
                user.set_password('author123')
                user.save()
                users.append(user)
        
        self.stdout.write(self.style.SUCCESS(f'✓ Created/Found {len(users)} author accounts'))

        # Create categories
        categories_list = list(self.PROFESSIONAL_BLOG_TOPICS.keys())
        categories = {}

        for category_name in categories_list:
            category, created = Category.objects.get_or_create(
                name=category_name,
                defaults={
                    'slug': slugify(category_name),
                    'description': f'Explore latest {category_name.lower()} trends, insights, and tutorials.'
                }
            )
            categories[category_name] = category
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created category: {category_name}'))

        # Create posts
        posts_created = 0
        existing_posts = Post.objects.count()
        
        for i in range(num_posts):
            category_name = random.choice(categories_list)
            category = categories[category_name]

            # Get professional title
            titles = self.PROFESSIONAL_BLOG_TOPICS.get(category_name, [])
            if titles:
                title = random.choice(titles)
            else:
                title = fake.sentence(nb_words=random.randint(4, 8)).rstrip('.')

            # Check if post already exists
            if Post.objects.filter(title=title).exists():
                # Modify title slightly
                title = f"{title} - Part {random.randint(1, 5)}"

            # Generate content with HTML structure
            content_paragraphs = []
            
            # Add an intro paragraph
            intro = f"<p><strong>Introduction</strong></p><p>{fake.paragraph(nb_sentences=3)}</p>"
            content_paragraphs.append(intro)
            
            # Add multiple content sections
            for j in range(random.randint(3, 5)):
                section_title = f"<h3>Section {j + 1}: {fake.sentence(nb_words=4).rstrip('.')}</h3>"
                section_content = f"<p>{fake.paragraph(nb_sentences=random.randint(3, 5))}</p>"
                content_paragraphs.append(section_title + section_content)
            
            # Add conclusion
            conclusion = f"<h3>Conclusion</h3><p>{fake.paragraph(nb_sentences=3)}</p>"
            content_paragraphs.append(conclusion)
            
            content = ''.join(content_paragraphs)
            
            # Create post
            try:
                post = Post.objects.create(
                    title=title,
                    slug=slugify(title)[:200],
                    author=random.choice(users),
                    category=category,
                    content=content,
                    excerpt=fake.text(max_nb_chars=180),
                    status=random.choice(['published', 'published', 'published', 'draft']),
                    views=random.randint(10, 500)
                )

                # Add tags
                tag_names = [fake.word() for _ in range(random.randint(2, 5))]
                post.tags.add(*tag_names)

                posts_created += 1
                
                if (posts_created) % 10 == 0:
                    self.stdout.write(f'  Created {posts_created}/{num_posts} posts...')

            except Exception as e:
                self.stdout.write(self.style.WARNING(f'Skipped post "{title}": {str(e)[:50]}'))

        self.stdout.write(
            self.style.SUCCESS(
                f'✓ Successfully created {posts_created} new posts!'
            )
        )
        total_posts = existing_posts + posts_created
        self.stdout.write(
            self.style.SUCCESS(
                f'✓ Total posts in blog: {total_posts}'
            )
        )
        self.stdout.write(
            self.style.SUCCESS(
                f'Your blog is now ready with {len(categories)} categories and {len(users)} authors!'
            )
        )
