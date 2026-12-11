"""Forms for Custom Admin Dashboard CRUD modules."""

from django import forms

from core.models import FAQ, Profile, ProfileExperience, Service, SiteSettings
from core.validators import validate_image_file
from portfolio.models import Project, ProjectCategory, ProjectImage, TechStack


class ProjectForm(forms.ModelForm):
    remove_thumbnail = forms.BooleanField(required=False, label='Hapus gambar sampul saat ini')

    class Meta:
        model = Project
        fields = [
            'title',
            'slug',
            'category',
            'year',
            'client_or_type',
            'role',
            'summary',
            'problem_statement',
            'solution_description',
            'key_features',
            'tech_stacks',
            'thumbnail',
            'live_url',
            'repo_url',
            'extra_url',
            'extra_url_label',
            'status',
            'is_featured',
            'order',
        ]
        widgets = {
            'tech_stacks': forms.CheckboxSelectMultiple(),
        }

    def clean_year(self):
        year = self.cleaned_data.get('year')
        if year is not None and (year < 2000 or year > 2100):
            raise forms.ValidationError('Masukkan tahun yang valid (antara 2000 hingga 2100).')
        return year


class ProjectImageForm(forms.ModelForm):
    class Meta:
        model = ProjectImage
        fields = ['caption', 'order']


def validate_gallery_uploads(files):
    """Validate a list of uploaded gallery image files and return list of error strings."""
    errors = []
    for f in files:
        try:
            validate_image_file(f)
        except forms.ValidationError as exc:
            for msg in exc.messages:
                errors.append(f'{f.name}: {msg}')
    return errors


class ProjectCategoryForm(forms.ModelForm):
    class Meta:
        model = ProjectCategory
        fields = ['name', 'slug', 'order']


class TechStackForm(forms.ModelForm):
    class Meta:
        model = TechStack
        fields = ['name', 'slug', 'group', 'show_on_profile', 'order']


class ProfileForm(forms.ModelForm):
    remove_photo = forms.BooleanField(required=False, label='Hapus foto profil saat ini')
    remove_cv = forms.BooleanField(required=False, label='Hapus file CV PDF saat ini')

    class Meta:
        model = Profile
        fields = [
            'full_name',
            'role_title',
            'location',
            'availability_text',
            'is_available',
            'short_bio',
            'full_bio',
            'photo',
            'cv_file',
            'email',
            'github_url',
            'linkedin_url',
            'website_url',
        ]


class ProfileExperienceForm(forms.ModelForm):
    class Meta:
        model = ProfileExperience
        fields = ['entry_type', 'title', 'organization', 'period', 'description', 'order', 'is_active']


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = ['icon', 'title', 'description', 'order', 'is_active']


class FAQForm(forms.ModelForm):
    class Meta:
        model = FAQ
        fields = ['question', 'answer', 'order', 'is_active']


class SiteSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        fields = [
            'site_name',
            'meta_description',
            'whatsapp_number',
            'wa_msg_default',
            'wa_msg_new',
            'wa_msg_improve',
            'wa_msg_consult',
            'footer_tagline',
        ]
