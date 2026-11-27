"""Initial portfolio content shared by startup and the optional content importer."""
import json
from urllib.parse import urlsplit


PROJECTS = (
    {
        'name': 'Hawlak',
        'name_ar': 'حولك',
        'url': 'https://hawlak.net/',
        'category': 'Classified Ads Platform',
        'category_ar': 'منصة إعلانات مبوبة',
        'description': (
            'Hawlak is a classified ads platform that brings listings together in a clear digital destination. '
            'Built with Laravel and PHP, the project provides a web experience centered on presenting ads '
            'and helping visitors explore available offers.'
        ),
        'description_ar': (
            'حولك منصة إعلانات مبوبة تجمع الإعلانات في وجهة رقمية واضحة ومنظمة. '
            'بُني المشروع باستخدام Laravel وPHP، ويقدم تجربة ويب تتمحور حول عرض الإعلانات '
            'وتسهيل استكشاف العروض المتاحة أمام الزوار.'
        ),
        'image': '/static/images/projects/hawlak.png',
        'extra': json.dumps({'technologies': ['Laravel', 'PHP']}, ensure_ascii=False),
        'extra_ar': json.dumps({'technologies': ['Laravel', 'PHP']}, ensure_ascii=False),
        'published': True,
        'featured': True,
        'order': 0,
    },
    {
        'name': 'Tawkid',
        'name_ar': 'توكيد',
        'url': 'https://tawkidsa.com/',
        'category': 'Online Learning Platform',
        'category_ar': 'منصة تعلم إلكتروني',
        'description': (
            'Tawkid is an online learning platform offering a digital destination for educational content '
            'and learning services. The project presents its educational offering through a focused web '
            'experience, with an emphasis on clear information and accessible navigation.'
        ),
        'description_ar': (
            'توكيد منصة تعلم إلكتروني تقدم وجهة رقمية للمحتوى والخدمات التعليمية. '
            'يعرض المشروع ما تقدمه المنصة من فرص للتعلم ضمن تجربة ويب منظمة، '
            'مع التركيز على وضوح المعلومات وسهولة التنقل والوصول إلى المحتوى.'
        ),
        'image': '/static/images/projects/tawkid.png',
        'extra': '',
        'extra_ar': '',
        'published': True,
        'featured': True,
        'order': 1,
    },
)

BUNDLED_PROJECT_IMAGES = frozenset(project['image'] for project in PROJECTS)
PROJECT_ALIASES = (
    ('Hawlak', 'حولك'),
    ('Tawkid', 'توكيد', 'Tawkid Learning Platform', 'منصة توكيد التعليمية'),
)


def normalized_name(value):
    return ''.join(character for character in str(value or '').casefold() if character.isalnum())


def project_keys(project):
    """Compare bilingual names and site URLs, ignoring www, queries and trailing slashes."""
    keys = {'name:' + normalized_name(project.get(field)) for field in ('name', 'name_ar') if normalized_name(project.get(field))}
    try:
        url = urlsplit(str(project.get('url') or '').strip())
        if url.scheme in ('http', 'https') and url.hostname:
            hostname = url.hostname.casefold().removeprefix('www.')
            keys.add('url:' + hostname + url.path.rstrip('/'))
    except ValueError:
        pass
    for initial, aliases in zip(PROJECTS, PROJECT_ALIASES):
        alias_keys = {'name:' + normalized_name(alias) for alias in aliases}
        hostname = urlsplit(initial['url']).hostname
        alias_keys.add('url:' + hostname)
        if keys & alias_keys:
            keys |= alias_keys
    return keys


def same_project(first, second):
    return bool(project_keys(first) & project_keys(second))
