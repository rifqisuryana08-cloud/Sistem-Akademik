from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.contrib import messages
from django.db import transaction

from .models import Matakuliah, Mahasiswa, KRS, KRSDetail


class HomeView(TemplateView):
	template_name = 'core/home.html'


class MatakuliahListView(ListView):
	model = Matakuliah
	template_name = 'core/matakuliah_list.html'
	context_object_name = 'matakuliah_list'


class MatakuliahCreateView(CreateView):
	model = Matakuliah
	fields = ['kode', 'nama', 'sks', 'dosen']
	template_name = 'core/matakuliah_form.html'
	success_url = reverse_lazy('core:matakuliah_list')

	def form_valid(self, form):
		messages.success(self.request, f"Matakuliah {form.instance.kode} berhasil ditambahkan")
		return super().form_valid(form)


class MatakuliahUpdateView(UpdateView):
	model = Matakuliah
	fields = ['kode', 'nama', 'sks', 'dosen']
	template_name = 'core/matakuliah_form.html'
	success_url = reverse_lazy('core:matakuliah_list')

	def form_valid(self, form):
		messages.success(self.request, f"Matakuliah {form.instance.kode} berhasil diupdate")
		return super().form_valid(form)


class MatakuliahDeleteView(DeleteView):
	model = Matakuliah
	template_name = 'core/matakuliah_confirm_delete.html'
	success_url = reverse_lazy('core:matakuliah_list')


class MahasiswaListView(ListView):
	model = Mahasiswa
	template_name = 'core/mahasiswa_list.html'
	context_object_name = 'mahasiswa_list'


from django.contrib.auth import get_user_model
from django import forms

class MahasiswaForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, required=True, label='Nama Depan')
    last_name = forms.CharField(max_length=150, required=False, label='Nama Belakang')
    email = forms.EmailField(required=False, label='Email')
    
    class Meta:
        model = Mahasiswa
        fields = ['nim', 'angkatan', 'prodi']
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name
            self.fields['email'].initial = self.instance.user.email


class MahasiswaCreateView(CreateView):
    model = Mahasiswa
    form_class = MahasiswaForm
    template_name = 'core/mahasiswa_form.html'
    success_url = reverse_lazy('core:mahasiswa_list')

    @transaction.atomic
    def form_valid(self, form):
        # Create User instance first
        User = get_user_model()
        user = User.objects.create(
            username=form.cleaned_data['nim'],  # Use NIM as username
            first_name=form.cleaned_data['first_name'],
            last_name=form.cleaned_data['last_name'],
            email=form.cleaned_data['email'],
            role=User.Role.MAHASISWA
        )
        
        # Create Mahasiswa instance
        mahasiswa = form.save(commit=False)
        mahasiswa.user = user
        mahasiswa.save()
        
        messages.success(self.request, f"Mahasiswa {mahasiswa.nim} berhasil ditambahkan")
        return HttpResponseRedirect(self.get_success_url())


class MahasiswaUpdateView(UpdateView):
    model = Mahasiswa
    form_class = MahasiswaForm
    template_name = 'core/mahasiswa_form.html'
    success_url = reverse_lazy('core:mahasiswa_list')

    @transaction.atomic
    def form_valid(self, form):
        # Update User instance
        user = self.object.user
        user.first_name = form.cleaned_data['first_name']
        user.last_name = form.cleaned_data['last_name']
        user.email = form.cleaned_data['email']
        user.save()
        
        # Update Mahasiswa instance
        mahasiswa = form.save()
        
        messages.success(self.request, f"Data mahasiswa {mahasiswa.nim} berhasil diupdate")
        return HttpResponseRedirect(self.get_success_url())


class MahasiswaDeleteView(DeleteView):
	model = Mahasiswa
	template_name = 'core/mahasiswa_confirm_delete.html'
	success_url = reverse_lazy('core:mahasiswa_list')


class KRSListView(LoginRequiredMixin, ListView):
	model = KRS
	template_name = 'core/krs_list.html'
	context_object_name = 'krs_list'

	def get_queryset(self):
		if hasattr(self.request.user, 'mahasiswa_profile'):
			return KRS.objects.filter(mahasiswa=self.request.user.mahasiswa_profile)
		return KRS.objects.all()


from django.core.exceptions import ValidationError

class KRSCreateView(LoginRequiredMixin, CreateView):
    model = KRS
    template_name = 'core/krs_form.html'
    fields = ['semester']
    success_url = reverse_lazy('core:krs_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['matakuliah_list'] = Matakuliah.objects.all()
        return context

    @transaction.atomic
    def form_valid(self, form):
        try:
            if not hasattr(self.request.user, 'mahasiswa_profile'):
                raise ValidationError("Only students can create KRS")
            
            krs = form.save(commit=False)
            krs.mahasiswa = self.request.user.mahasiswa_profile
            krs.status = KRS.Status.DRAFT
            krs.save()
            
            matakuliah_ids = self.request.POST.getlist('matakuliah')
            if not matakuliah_ids:
                raise ValidationError("Please select at least one course")
                
            # Create KRS details
            details = []
            for mk_id in matakuliah_ids:
                try:
                    matakuliah = Matakuliah.objects.get(id=mk_id)
                    details.append(
                        KRSDetail(
                            krs=krs,
                            matakuliah=matakuliah
                        )
                    )
                except Matakuliah.DoesNotExist:
                    raise ValidationError(f"Invalid course selected")
            
            # Bulk create all KRS details
            KRSDetail.objects.bulk_create(details)
            
            messages.success(self.request, "KRS berhasil dibuat")
            return HttpResponseRedirect(self.get_success_url())
            
        except ValidationError as e:
            messages.error(self.request, str(e))
            return self.form_invalid(form)
        except Exception as e:
            messages.error(self.request, f"Error creating KRS: {str(e)}")
            return self.form_invalid(form)


class KRSDetailView(LoginRequiredMixin, DetailView):
	model = KRS
	template_name = 'core/krs_detail.html'
	context_object_name = 'krs'


class KRSUpdateView(LoginRequiredMixin, UpdateView):
	model = KRS
	template_name = 'core/krs_form.html'
	fields = ['semester', 'matakuliah']
	success_url = reverse_lazy('core:krs_list')

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		context['matakuliah_list'] = Matakuliah.objects.all()
		return context


@login_required
def krs_submit(request, pk):
	krs = get_object_or_404(KRS, pk=pk)
	try:
		krs.submit()
		messages.success(request, 'KRS berhasil disubmit untuk persetujuan')
	except Exception as e:
		messages.error(request, str(e))
	return HttpResponseRedirect(reverse_lazy('core:krs_detail', kwargs={'pk': pk}))
