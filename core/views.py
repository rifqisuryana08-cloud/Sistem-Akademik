from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.contrib import messages
from django.db import transaction
from django.contrib.admin.views.decorators import staff_member_required
from django.utils.decorators import method_decorator
from django.views import View
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
import json

from .utils.recommender import recommend_alternatives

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
def jadwal_list(request):
    """Render a clean schedule page grouped by day and optionally filtered by semester.

    URL: /jadwal/?semester=2026/1
    """
    days = ['Senin','Selasa','Rabu','Kamis','Jumat']
    semester = request.GET.get('semester')
    qs = JadwalKuliah.objects.select_related('matakuliah','matakuliah__dosen').order_by('hari','jam_mulai')
    if semester:
        qs = qs.filter(semester=semester)
    grouped = {day: qs.filter(hari=day) for day in days}
    return render(request, 'core/jadwal_list.html', {'grouped': grouped, 'semester': semester})


@login_required
def grade_list(request):
    """List grades. Staff sees all, students see their own grades."""
    from .models import KRSDetail
    if request.user.is_staff:
        qs = KRSDetail.objects.select_related('krs__mahasiswa','matakuliah').order_by('krs__mahasiswa__nim')
    else:
        if not hasattr(request.user, 'mahasiswa_profile'):
            return HttpResponse(status=403)
        qs = KRSDetail.objects.filter(krs__mahasiswa=request.user.mahasiswa_profile).select_related('matakuliah')
    return render(request, 'core/grade_list.html', {'grades': qs})


@login_required
def grade_detail(request, nim):
    """Show grade detail / transcript preview for a student (by nim)."""
    from .models import KRSDetail, Mahasiswa
    m = get_object_or_404(Mahasiswa, nim=nim)
    if not request.user.is_staff and getattr(request.user, 'mahasiswa_profile', None) != m:
        return HttpResponse(status=403)
    details = KRSDetail.objects.filter(krs__mahasiswa=m).select_related('matakuliah','krs')
    # Simple summary: calculate average numeric grade if present
    nums = [float(d.nilai_angka) for d in details if d.nilai_angka is not None]
    avg = float(sum(nums)/len(nums)) if nums else None
    return render(request, 'core/grade_detail.html', {'mahasiswa': m, 'details': details, 'avg': avg})


@login_required
def billing_list(request):
    """List billings. Staff sees all, students see their own."""
    if request.user.is_staff:
        qs = Billing.objects.select_related('mahasiswa__user').order_by('-created_at')
    else:
        if not hasattr(request.user, 'mahasiswa_profile'):
            return HttpResponse(status=403)
        qs = Billing.objects.filter(mahasiswa=request.user.mahasiswa_profile)
    return render(request, 'core/billing_list.html', {'billings': qs})


@login_required
def billing_detail(request, pk):
    bill = get_object_or_404(Billing, pk=pk)
    if not request.user.is_staff and getattr(request.user, 'mahasiswa_profile', None) != bill.mahasiswa:
        return HttpResponse(status=403)
    payments = bill.payments.all()
    return render(request, 'core/billing_detail.html', {'bill': bill, 'payments': payments})


@staff_member_required
def attendance_qr_page(request):
    """Render a simple staff page to pick schedule and show QR image."""
    schedules = JadwalKuliah.objects.select_related('matakuliah').order_by('hari','jam_mulai')
    return render(request, 'core/attendance_qr.html', {'schedules': schedules})


@login_required
def attendance_scan_page(request):
    """UI for manual scanning/testing of attendance token."""
    return render(request, 'core/attendance_scan.html')


@login_required
def attendance_history(request):
    """Show attendance history for current user (staff can view all)."""
    if request.user.is_staff:
        records = Attendance.objects.select_related('mahasiswa','jadwal__matakuliah').all()
    else:
        if not hasattr(request.user, 'mahasiswa_profile'):
            return HttpResponse(status=403)
        records = Attendance.objects.filter(mahasiswa=request.user.mahasiswa_profile).select_related('jadwal__matakuliah')
    return render(request, 'core/attendance_history.html', {'records': records})


@method_decorator(staff_member_required, name='dispatch')
class ScheduleRecommendView(View):
    """Admin-visible view to recommend alternative slots for a given Jadwal."""

    def get(self, request):
        jadwal_id = request.GET.get('jadwal')
        return render(request, 'core/admin/schedule_recommend.html', {'jadwal_id': jadwal_id})

    def post(self, request):
        try:
            payload = json.loads(request.body.decode() or request.POST.get('payload') or '{}')
        except Exception:
            return HttpResponseBadRequest('Invalid JSON payload')

        conflict = payload.get('conflict')
        available_slots = payload.get('available_slots', [])
        buffer_minutes = int(payload.get('buffer_minutes', 30))
        semester = payload.get('semester')
        top_n = int(payload.get('top_n', 3))

        if not conflict or not available_slots:
            return HttpResponseBadRequest('conflict and available_slots are required')

        results = recommend_alternatives(conflict, available_slots, buffer_minutes=buffer_minutes, semester=semester, top_n=top_n)
        return JsonResponse({'results': results})


@login_required
def grade_history_view(request, pk):
    from .models import Mahasiswa, GradeHistory
    from django.shortcuts import get_object_or_404
    from django.core.exceptions import PermissionDenied

    mahasiswa = get_object_or_404(Mahasiswa, pk=pk)

    # Permission: staff can view any, mahasiswa can view their own
    if not request.user.is_staff:
        if not (getattr(request.user, 'role', None) == request.user.Role.MAHASISWA and getattr(request.user, 'mahasiswa_profile', None) == mahasiswa):
            raise PermissionDenied()

    qs = GradeHistory.objects.filter(grade__krs__mahasiswa=mahasiswa).select_related('changed_by', 'grade__matakuliah')
    return render(request, 'core/grade_history.html', {'mahasiswa': mahasiswa, 'history': qs})


@login_required
def krs_submit(request, pk):
	krs = get_object_or_404(KRS, pk=pk)
	try:
		krs.submit()
		messages.success(request, 'KRS berhasil disubmit untuk persetujuan')
	except Exception as e:
		messages.error(request, str(e))
	return HttpResponseRedirect(reverse_lazy('core:krs_detail', kwargs={'pk': pk}))


from django.http import HttpResponse
from django.core.exceptions import PermissionDenied
from core.services.payment import handle_webhook
from django.contrib.admin.views.decorators import staff_member_required
from django.conf import settings
from core.services.attendance import token_to_png_bytes, generate_attendance_qr
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
import jwt
from django.http import JsonResponse
from .models import Mahasiswa, JadwalKuliah, Attendance, KRS, KRSDetail, Billing, Payment
from datetime import datetime

@csrf_exempt
def payment_webhook(request):
    """Endpoint to receive payment provider webhooks.

    Expects JSON body with at least: transaction_id, amount, status, billing_id, signature
    """
    if request.method != 'POST':
        return HttpResponse(status=405)
    try:
        payload = json.loads(request.body.decode() or '{}')
    except Exception:
        return HttpResponseBadRequest('Invalid JSON payload')

    try:
        handle_webhook(payload)
    except PermissionDenied:
        return HttpResponse(status=403)
    except ValueError:
        return HttpResponseBadRequest('Invalid payload')
    except Exception:
        return HttpResponse(status=500)

    return HttpResponse(status=200)


@staff_member_required
def attendance_qr(request, schedule_id):
    """Return a PNG QR image encoding a signed token for attendance (staff-only).

    GET /attendance/qr/<schedule_id>/
    """
    # Default validity can be configured via settings or URL param, but follow the function signature default for now
    valid_minutes = int(request.GET.get('valid_minutes', 15))

    try:
        img, token = generate_attendance_qr(schedule_id, valid_minutes=valid_minutes)
        # Convert image to PNG bytes
        from io import BytesIO
        buf = BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)
        return HttpResponse(buf.read(), content_type='image/png')
    except Exception:
        return HttpResponse(status=500)


@csrf_exempt
@require_POST
def attendance_scan(request):
    """POST /attendance/scan

    Body: JSON { token: ..., nim: 'xxx' }
    """
    try:
        payload = json.loads(request.body.decode() or '{}')
    except Exception:
        return JsonResponse({'success': False, 'message': 'Invalid JSON'}, status=400)

    token = payload.get('token')
    nim = payload.get('nim')
    if not token or not nim:
        return JsonResponse({'success': False, 'message': 'token and nim are required'}, status=400)

    # Decode token
    secret = getattr(settings, 'ATTENDANCE_SECRET', settings.SECRET_KEY)
    try:
        data = jwt.decode(token, secret, algorithms=['HS256'])
    except jwt.ExpiredSignatureError:
        return JsonResponse({'success': False, 'message': 'Token expired'}, status=400)
    except Exception:
        return JsonResponse({'success': False, 'message': 'Invalid token'}, status=400)

    schedule_id = data.get('schedule_id')
    if not schedule_id:
        return JsonResponse({'success': False, 'message': 'Invalid token payload'}, status=400)

    # Find schedule
    try:
        jadwal = JadwalKuliah.objects.select_related('matakuliah').get(pk=schedule_id)
    except JadwalKuliah.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Schedule not found'}, status=404)

    now = timezone.now()
    # Check day: map weekday to Indonesian day names used in JadwalKuliah.HARI_CHOICES
    weekday_map = {0: 'Senin', 1: 'Selasa', 2: 'Rabu', 3: 'Kamis', 4: 'Jumat', 5: 'Sabtu', 6: 'Minggu'}
    today_day = weekday_map[now.weekday()]
    if jadwal.hari != today_day:
        return JsonResponse({'success': False, 'message': 'No class today for this schedule'}, status=400)

    # Check scheduled start datetime
    scheduled_start = timezone.make_aware(datetime.combine(now.date(), jadwal.jam_mulai), timezone.get_current_timezone())
    delta = (now - scheduled_start).total_seconds()

    # Allowed window: from start to start + 30 minutes (allow early check-in up to start)
    if delta < -900:  # more than 15 minutes early
        return JsonResponse({'success': False, 'message': 'Too early to scan'}, status=400)

    if delta > 30 * 60:
        return JsonResponse({'success': False, 'message': 'Scan window expired'}, status=400)

    # Find mahasiswa
    try:
        mahasiswa = Mahasiswa.objects.get(nim=nim)
    except Mahasiswa.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Mahasiswa not found'}, status=404)

    # Check enrollment: Mahasiswa has KRS for same semester containing the matakuliah
    enrolled = KRS.objects.filter(mahasiswa=mahasiswa, semester=jadwal.semester, krsdetail__matakuliah=jadwal.matakuliah).exists()
    if not enrolled:
        return JsonResponse({'success': False, 'message': 'Mahasiswa not enrolled in this course for current semester'}, status=400)

    # Duplicate check: has an Attendance record for this jadwal and mahasiswa today
    exists_today = Attendance.objects.filter(mahasiswa=mahasiswa, jadwal=jadwal, scanned_at__date=now.date()).exists()
    if exists_today:
        return JsonResponse({'success': False, 'message': 'Attendance already recorded'}, status=400)

    # Determine status
    if delta <= 15 * 60:
        status = Attendance.Status.HADIR
    else:
        status = Attendance.Status.TERLAMBAT

    # Create attendance record
    att = Attendance.objects.create(mahasiswa=mahasiswa, jadwal=jadwal, status=status, message='Scanned via QR')

    return JsonResponse({'success': True, 'status': status.lower(), 'message': f'Attendance recorded as {status.lower()}'} , status=200)