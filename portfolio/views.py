"""Public views for portfolio listing and project case-study details."""

from urllib.parse import urlencode

from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from core.models import SiteSettings
from portfolio.models import Project, ProjectCategory, TechStack


def project_list(request):
    """Display published portfolio projects with category, tech stack, search, and pagination."""
    base_qs = (
        Project.objects.filter(status=Project.Status.PUBLISHED)
        .select_related('category')
        .prefetch_related('tech_stacks')
        .order_by('order', '-created_at')
    )
    total_published_count = base_qs.count()

    kategori = request.GET.get('kategori', '').strip()
    tech = request.GET.get('tech', '').strip()
    q = request.GET.get('q', '').strip()

    filtered_qs = base_qs
    if kategori:
        filtered_qs = filtered_qs.filter(category__slug=kategori)
    if tech:
        filtered_qs = filtered_qs.filter(tech_stacks__slug=tech)
    if q:
        filtered_qs = filtered_qs.filter(
            Q(title__icontains=q)
            | Q(summary__icontains=q)
            | Q(tech_stacks__name__icontains=q)
            | Q(category__name__icontains=q)
        )
    filtered_qs = filtered_qs.distinct()

    paginator = Paginator(filtered_qs, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    categories = (
        ProjectCategory.objects.filter(projects__status=Project.Status.PUBLISHED)
        .distinct()
        .order_by('order', 'name')
    )
    tech_stacks = (
        TechStack.objects.filter(projects__status=Project.Status.PUBLISHED)
        .distinct()
        .order_by('order', 'name')
    )

    active_category_obj = next((c for c in categories if c.slug == kategori), None)
    active_tech_obj = next((t for t in tech_stacks if t.slug == tech), None)

    query_params = {}
    if kategori:
        query_params['kategori'] = kategori
    if tech:
        query_params['tech'] = tech
    if q:
        query_params['q'] = q
    filter_querystring = urlencode(query_params)

    # Helper querystrings for category chips (keeping tech and q)
    def build_qs(**overrides):
        params = dict(query_params)
        for key, value in overrides.items():
            if value:
                params[key] = value
            else:
                params.pop(key, None)
        return urlencode(params)

    category_chips = [
        {
            'name': 'Semua',
            'slug': '',
            'is_active': not kategori,
            'qs': build_qs(kategori=''),
        }
    ]
    for cat in categories:
        category_chips.append(
            {
                'name': cat.name,
                'slug': cat.slug,
                'is_active': kategori == cat.slug,
                'qs': build_qs(kategori=cat.slug),
            }
        )

    context = {
        'page_obj': page_obj,
        'projects': page_obj.object_list,
        'total_published_count': total_published_count,
        'filtered_count': paginator.count,
        'categories': categories,
        'category_chips': category_chips,
        'tech_stacks': tech_stacks,
        'selected_kategori': kategori,
        'selected_tech': tech,
        'search_query': q,
        'active_category_obj': active_category_obj,
        'active_tech_obj': active_tech_obj,
        'has_active_filters': bool(kategori or tech or q),
        'filter_querystring': filter_querystring,
    }
    return render(request, 'portfolio/list.html', context)


def project_detail(request, slug):
    """Display project case study, gallery, tech stacks, external links, and related projects."""
    project = get_object_or_404(
        Project.objects.select_related('category').prefetch_related('tech_stacks', 'images'),
        slug=slug,
    )

    is_staff_user = request.user.is_authenticated and (
        request.user.is_staff or request.user.is_superuser
    )
    is_draft_preview = False
    if project.status != Project.Status.PUBLISHED:
        if is_staff_user:
            is_draft_preview = True
        else:
            raise Http404('Proyek tidak ditemukan.')

    related_qs = (
        Project.objects.filter(status=Project.Status.PUBLISHED)
        .exclude(pk=project.pk)
        .select_related('category')
        .prefetch_related('tech_stacks')
    )
    if project.category_id:
        same_category = list(
            related_qs.filter(category_id=project.category_id).order_by('order', '-created_at')[:3]
        )
        if len(same_category) < 3:
            seen_ids = [p.pk for p in same_category]
            more = list(
                related_qs.exclude(pk__in=seen_ids).order_by('order', '-created_at')[
                    : 3 - len(same_category)
                ]
            )
            related_projects = same_category + more
        else:
            related_projects = same_category
    else:
        related_projects = list(related_qs.order_by('order', '-created_at')[:3])

    site_settings = SiteSettings.get_solo()
    wa_project_message = (
        f'Halo {site_settings.site_name}, saya melihat proyek "{project.title}" '
        f'di portfolio Anda dan ingin mendiskusikan kebutuhan aplikasi serupa.'
    )
    wa_project_url = site_settings.get_wa_url(wa_project_message)

    og_image_url = ''
    if project.thumbnail:
        og_image_url = request.build_absolute_uri(project.thumbnail.url)

    context = {
        'project': project,
        'gallery_images': list(project.images.all()),
        'tech_stacks': list(project.tech_stacks.all()),
        'related_projects': related_projects,
        'is_draft_preview': is_draft_preview,
        'wa_project_url': wa_project_url,
        'og_image_url': og_image_url,
    }
    return render(request, 'portfolio/detail.html', context)
