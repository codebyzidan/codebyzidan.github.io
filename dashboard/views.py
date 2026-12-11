"""Custom Admin Dashboard views built with labb.io (labbui)."""

import os
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from core.models import FAQ, Profile, ProfileExperience, Service, SiteSettings
from dashboard.forms import (
    FAQForm,
    ProfileExperienceForm,
    ProfileForm,
    ProjectCategoryForm,
    ProjectForm,
    ProjectImageForm,
    ServiceForm,
    SiteSettingsForm,
    TechStackForm,
    validate_gallery_uploads,
)
from dashboard.mixins import is_dashboard_staff, staff_required
from portfolio.models import Project, ProjectCategory, ProjectImage, TechStack


def _safe_delete_file(file_field):
    if not file_field or not getattr(file_field, 'name', ''):
        return
    try:
        file_field.storage.delete(file_field.name)
    except OSError:
        pass


def _format_size(num_bytes):
    if num_bytes < 1024:
        return f'{num_bytes} B'
    if num_bytes < 1024 * 1024:
        return f'{num_bytes / 1024:.1f} KB'
    return f'{num_bytes / (1024 * 1024):.2f} MB'


# =============================================================================
# Authentication
# =============================================================================


def login_view(request):
    """Custom Admin Dashboard login view."""
    if is_dashboard_staff(request.user):
        return redirect('dashboard:index')

    next_url = request.POST.get('next') or request.GET.get('next') or ''
    error_message = ''
    username_value = ''

    if request.method == 'POST':
        username_value = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username_value, password=password)
        if user is None:
            error_message = 'Username atau kata sandi tidak valid.'
        elif not (user.is_staff or user.is_superuser):
            error_message = 'Akun ini tidak memiliki izin akses ke Dashboard Admin.'
        else:
            login(request, user)
            messages.success(request, f'Selamat datang kembali, {user.get_username()}.')
            if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            ):
                return redirect(next_url)
            return redirect('dashboard:index')

    return render(
        request,
        'dashboard/login.html',
        {
            'error_message': error_message,
            'username_value': username_value,
            'next_url': next_url,
        },
    )


@require_POST
@staff_required
def logout_view(request):
    """Log out admin user securely via POST with CSRF token."""
    logout(request)
    messages.success(request, 'Anda telah keluar dari Dashboard Admin.')
    return redirect('dashboard:login')


# =============================================================================
# Overview (/dashboard/)
# =============================================================================


@staff_required
def index(request):
    """Dashboard overview with stats, completeness indicators, and latest projects."""
    site_settings = SiteSettings.get_solo()
    profile = Profile.get_solo()

    total_projects = Project.objects.count()
    published_projects = Project.objects.filter(status=Project.Status.PUBLISHED).count()
    draft_projects = Project.objects.filter(status=Project.Status.DRAFT).count()
    featured_projects = Project.objects.filter(
        status=Project.Status.PUBLISHED, is_featured=True
    ).count()

    total_tech_stacks = TechStack.objects.count()
    total_categories = ProjectCategory.objects.count()
    active_services = Service.objects.filter(is_active=True).count()
    total_services = Service.objects.count()
    active_faqs = FAQ.objects.filter(is_active=True).count()
    total_faqs = FAQ.objects.count()

    recent_projects = (
        Project.objects.select_related('category')
        .prefetch_related('tech_stacks')
        .order_by('-updated_at')[:5]
    )

    has_photo = bool(profile.photo and profile.photo.name and profile.photo.storage.exists(profile.photo.name))
    has_cv = bool(profile.cv_file and profile.cv_file.name and profile.cv_file.storage.exists(profile.cv_file.name))
    has_whatsapp = bool(site_settings.get_wa_url())

    context = {
        'active_nav': 'index',
        'page_title': 'Ringkasan Dashboard',
        'breadcrumbs': [{'label': 'Ringkasan', 'url': ''}],
        'stats': {
            'total_projects': total_projects,
            'published_projects': published_projects,
            'draft_projects': draft_projects,
            'featured_projects': featured_projects,
            'total_tech_stacks': total_tech_stacks,
            'total_categories': total_categories,
            'active_services': active_services,
            'total_services': total_services,
            'active_faqs': active_faqs,
            'total_faqs': total_faqs,
        },
        'completeness': {
            'has_photo': has_photo,
            'has_cv': has_cv,
            'cv_updated_at': profile.cv_updated_at,
            'has_whatsapp': has_whatsapp,
            'whatsapp_number': site_settings.whatsapp_number,
        },
        'recent_projects': recent_projects,
    }
    return render(request, 'dashboard/index.html', context)


# =============================================================================
# Portfolio CRUD & Gallery (/dashboard/portfolio/)
# =============================================================================


@staff_required
def project_list(request):
    """List portfolio projects with status/featured/category filters, search, and pagination."""
    qs = (
        Project.objects.select_related('category')
        .prefetch_related('tech_stacks')
        .order_by('order', '-updated_at')
    )

    status_filter = request.GET.get('status', '').strip()
    category_filter = request.GET.get('kategori', '').strip()
    search_query = request.GET.get('q', '').strip()

    if status_filter == 'published':
        qs = qs.filter(status=Project.Status.PUBLISHED)
    elif status_filter == 'draft':
        qs = qs.filter(status=Project.Status.DRAFT)
    elif status_filter == 'featured':
        qs = qs.filter(is_featured=True)

    if category_filter:
        qs = qs.filter(category__slug=category_filter)

    if search_query:
        qs = qs.filter(
            Q(title__icontains=search_query)
            | Q(summary__icontains=search_query)
            | Q(client_or_type__icontains=search_query)
        )

    paginator = Paginator(qs, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    query_params = {}
    if status_filter:
        query_params['status'] = status_filter
    if category_filter:
        query_params['kategori'] = category_filter
    if search_query:
        query_params['q'] = search_query

    featured_published_count = Project.objects.filter(
        status=Project.Status.PUBLISHED, is_featured=True
    ).count()

    context = {
        'active_nav': 'portfolio',
        'page_title': 'Kelola Portfolio',
        'breadcrumbs': [
            {'label': 'Ringkasan', 'url': reverse('dashboard:index')},
            {'label': 'Portfolio', 'url': ''},
        ],
        'page_obj': page_obj,
        'projects': page_obj.object_list,
        'categories': ProjectCategory.objects.order_by('order', 'name'),
        'status_filter': status_filter,
        'category_filter': category_filter,
        'search_query': search_query,
        'filter_querystring': urlencode(query_params),
        'featured_published_count': featured_published_count,
    }
    return render(request, 'dashboard/portfolio/list.html', context)


def _render_project_form(request, project=None):
    is_edit = project is not None
    gallery_errors = []

    if request.method == 'POST':
        old_thumbnail = project.thumbnail if (is_edit and project.thumbnail) else None
        old_thumbnail_name = old_thumbnail.name if old_thumbnail else ''

        form = ProjectForm(request.POST, request.FILES, instance=project)
        gallery_files = request.FILES.getlist('gallery_images')
        gallery_errors = validate_gallery_uploads(gallery_files)

        if form.is_valid() and not gallery_errors:
            saved_project = form.save(commit=False)

            if form.cleaned_data.get('remove_thumbnail') and not request.FILES.get('thumbnail'):
                saved_project.thumbnail = None

            saved_project.save()
            form.save_m2m()

            if old_thumbnail_name and (
                not saved_project.thumbnail or saved_project.thumbnail.name != old_thumbnail_name
            ):
                _safe_delete_file(old_thumbnail)

            # Save uploaded multiple gallery images
            if gallery_files:
                next_order = (
                    saved_project.images.order_by('-order').values_list('order', flat=True).first()
                    or 0
                )
                for idx, img_file in enumerate(gallery_files, start=1):
                    ProjectImage.objects.create(
                        project=saved_project,
                        image=img_file,
                        order=next_order + idx,
                    )

            featured_count = Project.objects.filter(
                status=Project.Status.PUBLISHED, is_featured=True
            ).count()
            if saved_project.is_featured and featured_count > 3:
                messages.warning(
                    request,
                    f'Proyek "{saved_project.title}" disimpan. Saat ini ada {featured_count} proyek unggulan; beranda otomatis menampilkan 3 urutan teratas.',
                )
            else:
                action_label = 'diperbarui' if is_edit else 'ditambahkan'
                messages.success(request, f'Proyek "{saved_project.title}" berhasil {action_label}.')

            return redirect('dashboard:project_edit', pk=saved_project.pk)
    else:
        form = ProjectForm(instance=project)

    selected_stack_ids = set()
    if form.is_bound:
        selected_stack_ids = {int(v) for v in request.POST.getlist('tech_stacks') if v.isdigit()}
    elif is_edit:
        selected_stack_ids = set(project.tech_stacks.values_list('pk', flat=True))

    featured_published_count = Project.objects.filter(
        status=Project.Status.PUBLISHED, is_featured=True
    ).count()

    context = {
        'active_nav': 'portfolio',
        'page_title': f'Edit Proyek: {project.title}' if is_edit else 'Tambah Proyek Baru',
        'breadcrumbs': [
            {'label': 'Ringkasan', 'url': reverse('dashboard:index')},
            {'label': 'Portfolio', 'url': reverse('dashboard:project_list')},
            {'label': 'Edit Proyek' if is_edit else 'Tambah Proyek', 'url': ''},
        ],
        'form': form,
        'project': project,
        'is_edit': is_edit,
        'categories': ProjectCategory.objects.order_by('order', 'name'),
        'tech_stacks': TechStack.objects.order_by('group', 'order', 'name'),
        'tech_stack_groups': TechStack.Group.choices,
        'selected_stack_ids': selected_stack_ids,
        'gallery_images': list(project.images.order_by('order', 'id')) if is_edit else [],
        'gallery_errors': gallery_errors,
        'featured_published_count': featured_published_count,
    }
    return render(request, 'dashboard/portfolio/form.html', context)


@staff_required
def project_create(request):
    return _render_project_form(request, project=None)


@staff_required
def project_edit(request, pk):
    project = get_object_or_404(Project.objects.prefetch_related('tech_stacks', 'images'), pk=pk)
    return _render_project_form(request, project=project)


@require_POST
@staff_required
def project_delete(request, pk):
    """Delete a project and safely clean up its thumbnail and gallery files."""
    project = get_object_or_404(Project.objects.prefetch_related('images'), pk=pk)
    title = project.title
    files_to_delete = []
    if project.thumbnail:
        files_to_delete.append(project.thumbnail)
    for gallery_item in project.images.all():
        if gallery_item.image:
            files_to_delete.append(gallery_item.image)

    project.delete()
    for f in files_to_delete:
        _safe_delete_file(f)

    messages.success(request, f'Proyek "{title}" berhasil dihapus.')
    return redirect('dashboard:project_list')


@require_POST
@staff_required
def project_image_update(request, project_pk, image_pk):
    """Update caption and order of a project gallery image."""
    project = get_object_or_404(Project, pk=project_pk)
    img = get_object_or_404(ProjectImage, pk=image_pk, project=project)
    form = ProjectImageForm(request.POST, instance=img)
    if form.is_valid():
        form.save()
        messages.success(request, 'Detail gambar galeri berhasil diperbarui.')
    else:
        messages.error(request, 'Gagal memperbarui gambar galeri. Periksa input Anda.')
    return redirect('dashboard:project_edit', pk=project.pk)


@require_POST
@staff_required
def project_image_delete(request, project_pk, image_pk):
    """Delete a single gallery image and clean up its stored media file."""
    project = get_object_or_404(Project, pk=project_pk)
    img = get_object_or_404(ProjectImage, pk=image_pk, project=project)
    file_ref = img.image
    img.delete()
    _safe_delete_file(file_ref)
    messages.success(request, 'Gambar galeri berhasil dihapus.')
    return redirect('dashboard:project_edit', pk=project.pk)


@require_POST
@staff_required
def quick_tech_stack(request):
    """Quickly add a new TechStack via AJAX from the project form."""
    name = request.POST.get('name', '').strip()
    group = request.POST.get('group', TechStack.Group.BACKEND).strip()
    valid_groups = {choice[0] for choice in TechStack.Group.choices}
    if not name:
        return JsonResponse({'ok': False, 'error': 'Nama tech stack wajib diisi.'}, status=400)
    if group not in valid_groups:
        group = TechStack.Group.BACKEND

    existing = TechStack.objects.filter(name__iexact=name).first()
    if existing:
        return JsonResponse(
            {
                'ok': True,
                'created': False,
                'id': existing.pk,
                'name': existing.name,
                'group': existing.get_group_display(),
            }
        )

    stack = TechStack.objects.create(name=name, group=group, show_on_profile=True)
    return JsonResponse(
        {
            'ok': True,
            'created': True,
            'id': stack.pk,
            'name': stack.name,
            'group': stack.get_group_display(),
        },
        status=201,
    )


# =============================================================================
# Taxonomies: Categories & Tech Stacks (/dashboard/taxonomies/)
# =============================================================================


@staff_required
def taxonomy_list(request):
    """Manage ProjectCategory and TechStack in a tabbed labb interface."""
    active_tab = request.GET.get('tab', 'categories')
    if active_tab not in ('categories', 'tech'):
        active_tab = 'categories'

    edit_category = None
    edit_category_id = request.GET.get('edit_category')
    if edit_category_id and edit_category_id.isdigit():
        edit_category = ProjectCategory.objects.filter(pk=int(edit_category_id)).first()
        if edit_category:
            active_tab = 'categories'

    edit_tech = None
    edit_tech_id = request.GET.get('edit_tech')
    if edit_tech_id and edit_tech_id.isdigit():
        edit_tech = TechStack.objects.filter(pk=int(edit_tech_id)).first()
        if edit_tech:
            active_tab = 'tech'

    categories = ProjectCategory.objects.annotate(project_count=Count('projects')).order_by(
        'order', 'name'
    )
    tech_stacks = TechStack.objects.annotate(project_count=Count('projects')).order_by(
        'order', 'name'
    )

    context = {
        'active_nav': 'taxonomies',
        'page_title': 'Kategori & Tech Stack',
        'breadcrumbs': [
            {'label': 'Ringkasan', 'url': reverse('dashboard:index')},
            {'label': 'Kategori & Tech Stack', 'url': ''},
        ],
        'active_tab': active_tab,
        'is_categories_tab': active_tab == 'categories',
        'is_tech_tab': active_tab == 'tech',
        'categories': categories,
        'tech_stacks': tech_stacks,
        'edit_category': edit_category,
        'edit_tech': edit_tech,
        'category_form': ProjectCategoryForm(instance=edit_category),
        'tech_form': TechStackForm(instance=edit_tech),
        'tech_groups': TechStack.Group.choices,
    }
    return render(request, 'dashboard/taxonomies/list.html', context)


@require_POST
@staff_required
def category_save(request):
    pk = request.POST.get('pk', '').strip()
    instance = get_object_or_404(ProjectCategory, pk=int(pk)) if pk.isdigit() else None
    form = ProjectCategoryForm(request.POST, instance=instance)
    if form.is_valid():
        cat = form.save()
        action = 'diperbarui' if instance else 'ditambahkan'
        messages.success(request, f'Kategori "{cat.name}" berhasil {action}.')
    else:
        for field_errors in form.errors.values():
            for err in field_errors:
                messages.error(request, err)
    return redirect(f"{reverse('dashboard:taxonomy_list')}?tab=categories")


@require_POST
@staff_required
def category_delete(request, pk):
    cat = get_object_or_404(ProjectCategory, pk=pk)
    name = cat.name
    cat.delete()
    messages.success(request, f'Kategori "{name}" berhasil dihapus.')
    return redirect(f"{reverse('dashboard:taxonomy_list')}?tab=categories")


@require_POST
@staff_required
def tech_save(request):
    pk = request.POST.get('pk', '').strip()
    instance = get_object_or_404(TechStack, pk=int(pk)) if pk.isdigit() else None
    form = TechStackForm(request.POST, instance=instance)
    if form.is_valid():
        stack = form.save()
        action = 'diperbarui' if instance else 'ditambahkan'
        messages.success(request, f'Tech Stack "{stack.name}" berhasil {action}.')
    else:
        for field_errors in form.errors.values():
            for err in field_errors:
                messages.error(request, err)
    return redirect(f"{reverse('dashboard:taxonomy_list')}?tab=tech")


@require_POST
@staff_required
def tech_delete(request, pk):
    stack = get_object_or_404(TechStack, pk=pk)
    name = stack.name
    stack.delete()
    messages.success(request, f'Tech Stack "{name}" berhasil dihapus.')
    return redirect(f"{reverse('dashboard:taxonomy_list')}?tab=tech")


# =============================================================================
# Profile, Photo, CV & Experiences (/dashboard/profile/)
# =============================================================================


@staff_required
def profile_edit(request):
    """Manage owner profile, profile photo, CV PDF upload, and experience timeline."""
    profile = Profile.get_solo()

    if request.method == 'POST':
        old_photo = profile.photo if profile.photo else None
        old_photo_name = old_photo.name if old_photo else ''
        old_cv = profile.cv_file if profile.cv_file else None
        old_cv_name = old_cv.name if old_cv else ''

        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            updated_profile = form.save(commit=False)

            if form.cleaned_data.get('remove_photo') and not request.FILES.get('photo'):
                updated_profile.photo = None
            if form.cleaned_data.get('remove_cv') and not request.FILES.get('cv_file'):
                updated_profile.cv_file = None

            updated_profile.save()

            if old_photo_name and (
                not updated_profile.photo or updated_profile.photo.name != old_photo_name
            ):
                _safe_delete_file(old_photo)
            if old_cv_name and (
                not updated_profile.cv_file or updated_profile.cv_file.name != old_cv_name
            ):
                _safe_delete_file(old_cv)

            messages.success(request, 'Profil, foto, dan data CV berhasil diperbarui.')
            return redirect('dashboard:profile_edit')
    else:
        form = ProfileForm(instance=profile)

    edit_exp = None
    edit_exp_id = request.GET.get('edit_exp')
    if edit_exp_id and edit_exp_id.isdigit():
        edit_exp = ProfileExperience.objects.filter(profile=profile, pk=int(edit_exp_id)).first()

    experiences = profile.experiences.order_by('order', '-id')

    cv_info = None
    if profile.cv_file and profile.cv_file.name and profile.cv_file.storage.exists(profile.cv_file.name):
        try:
            cv_size = _format_size(profile.cv_file.size)
        except OSError:
            cv_size = ''
        cv_info = {
            'name': os.path.basename(profile.cv_file.name),
            'size': cv_size,
            'url': profile.cv_file.url,
            'updated_at': profile.cv_updated_at,
        }

    photo_exists = bool(
        profile.photo and profile.photo.name and profile.photo.storage.exists(profile.photo.name)
    )

    context = {
        'active_nav': 'profile',
        'page_title': 'Profil, Pengalaman & CV',
        'breadcrumbs': [
            {'label': 'Ringkasan', 'url': reverse('dashboard:index')},
            {'label': 'Profil & CV', 'url': ''},
        ],
        'profile': profile,
        'form': form,
        'photo_exists': photo_exists,
        'cv_info': cv_info,
        'experiences': experiences,
        'edit_exp': edit_exp,
        'exp_form': ProfileExperienceForm(instance=edit_exp),
        'entry_types': ProfileExperience.EntryType.choices,
    }
    return render(request, 'dashboard/profile/edit.html', context)


@require_POST
@staff_required
def experience_save(request):
    profile = Profile.get_solo()
    pk = request.POST.get('pk', '').strip()
    instance = (
        get_object_or_404(ProfileExperience, profile=profile, pk=int(pk))
        if pk.isdigit()
        else None
    )
    form = ProfileExperienceForm(request.POST, instance=instance)
    if form.is_valid():
        exp = form.save(commit=False)
        exp.profile = profile
        exp.save()
        action = 'diperbarui' if instance else 'ditambahkan'
        messages.success(request, f'Riwayat "{exp.title}" berhasil {action}.')
    else:
        for field_errors in form.errors.values():
            for err in field_errors:
                messages.error(request, err)
    return redirect(f"{reverse('dashboard:profile_edit')}#riwayat")


@require_POST
@staff_required
def experience_delete(request, pk):
    profile = Profile.get_solo()
    exp = get_object_or_404(ProfileExperience, profile=profile, pk=pk)
    title = exp.title
    exp.delete()
    messages.success(request, f'Riwayat "{title}" berhasil dihapus.')
    return redirect(f"{reverse('dashboard:profile_edit')}#riwayat")


# =============================================================================
# Services (/dashboard/services/)
# =============================================================================


@staff_required
def service_list(request):
    edit_service = None
    edit_id = request.GET.get('edit')
    if edit_id and edit_id.isdigit():
        edit_service = Service.objects.filter(pk=int(edit_id)).first()

    services = Service.objects.order_by('order', 'id')
    context = {
        'active_nav': 'services',
        'page_title': 'Kelola Layanan',
        'breadcrumbs': [
            {'label': 'Ringkasan', 'url': reverse('dashboard:index')},
            {'label': 'Layanan', 'url': ''},
        ],
        'services': services,
        'edit_service': edit_service,
        'form': ServiceForm(instance=edit_service),
    }
    return render(request, 'dashboard/services/list.html', context)


@require_POST
@staff_required
def service_save(request):
    pk = request.POST.get('pk', '').strip()
    instance = get_object_or_404(Service, pk=int(pk)) if pk.isdigit() else None
    form = ServiceForm(request.POST, instance=instance)
    if form.is_valid():
        service = form.save()
        action = 'diperbarui' if instance else 'ditambahkan'
        messages.success(request, f'Layanan "{service.title}" berhasil {action}.')
    else:
        for field_errors in form.errors.values():
            for err in field_errors:
                messages.error(request, err)
    return redirect('dashboard:service_list')


@require_POST
@staff_required
def service_delete(request, pk):
    service = get_object_or_404(Service, pk=pk)
    title = service.title
    service.delete()
    messages.success(request, f'Layanan "{title}" berhasil dihapus.')
    return redirect('dashboard:service_list')


# =============================================================================
# FAQ (/dashboard/faq/)
# =============================================================================


@staff_required
def faq_list(request):
    edit_faq = None
    edit_id = request.GET.get('edit')
    if edit_id and edit_id.isdigit():
        edit_faq = FAQ.objects.filter(pk=int(edit_id)).first()

    faqs = FAQ.objects.order_by('order', 'id')
    context = {
        'active_nav': 'faq',
        'page_title': 'Kelola FAQ',
        'breadcrumbs': [
            {'label': 'Ringkasan', 'url': reverse('dashboard:index')},
            {'label': 'FAQ', 'url': ''},
        ],
        'faqs': faqs,
        'edit_faq': edit_faq,
        'form': FAQForm(instance=edit_faq),
    }
    return render(request, 'dashboard/faq/list.html', context)


@require_POST
@staff_required
def faq_save(request):
    pk = request.POST.get('pk', '').strip()
    instance = get_object_or_404(FAQ, pk=int(pk)) if pk.isdigit() else None
    form = FAQForm(request.POST, instance=instance)
    if form.is_valid():
        faq = form.save()
        action = 'diperbarui' if instance else 'ditambahkan'
        messages.success(request, f'FAQ "{faq.question[:50]}" berhasil {action}.')
    else:
        for field_errors in form.errors.values():
            for err in field_errors:
                messages.error(request, err)
    return redirect('dashboard:faq_list')


@require_POST
@staff_required
def faq_delete(request, pk):
    faq = get_object_or_404(FAQ, pk=pk)
    faq.delete()
    messages.success(request, 'Pertanyaan FAQ berhasil dihapus.')
    return redirect('dashboard:faq_list')


# =============================================================================
# Site Settings & WhatsApp (/dashboard/settings/)
# =============================================================================


@staff_required
def settings_edit(request):
    site_settings = SiteSettings.get_solo()
    if request.method == 'POST':
        form = SiteSettingsForm(request.POST, instance=site_settings)
        if form.is_valid():
            form.save()
            messages.success(request, 'Pengaturan situs dan WhatsApp berhasil disimpan.')
            return redirect('dashboard:settings_edit')
    else:
        form = SiteSettingsForm(instance=site_settings)

    wa_previews = {
        'default': site_settings.get_wa_url(site_settings.wa_msg_default),
        'new': site_settings.get_wa_url(site_settings.wa_msg_new),
        'improve': site_settings.get_wa_url(site_settings.wa_msg_improve),
        'consult': site_settings.get_wa_url(site_settings.wa_msg_consult),
    }

    context = {
        'active_nav': 'settings',
        'page_title': 'Pengaturan Situs & WhatsApp',
        'breadcrumbs': [
            {'label': 'Ringkasan', 'url': reverse('dashboard:index')},
            {'label': 'Pengaturan Situs', 'url': ''},
        ],
        'form': form,
        'site_settings': site_settings,
        'wa_previews': wa_previews,
    }
    return render(request, 'dashboard/settings/edit.html', context)
