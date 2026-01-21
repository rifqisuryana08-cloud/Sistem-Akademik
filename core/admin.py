from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from .models import User, Admin, Dosen, Mahasiswa, Matakuliah, JadwalKuliah, Billing, Payment
from .models import Notification
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.http import HttpResponse
from django.conf import settings
import io
import zipfile
from django.urls import reverse
from .utils.schedule import detect_schedule_conflict
from .utils.transcript import build_transcript_context, render_transcript_html, generate_transcript_pdf


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
	fieldsets = DjangoUserAdmin.fieldsets + (
		('Role', {'fields': ('role',)}),
	)


@admin.register(Admin)
class AdminAdmin(admin.ModelAdmin):
	list_display = ('user', 'phone')


@admin.register(Dosen)
class DosenAdmin(admin.ModelAdmin):
	list_display = ('user', 'nidn', 'prodi')


@admin.register(Mahasiswa)
class MahasiswaAdmin(admin.ModelAdmin):
	list_display = ('user', 'nim', 'angkatan', 'prodi', 'get_ipk')
	actions = ['export_ipk_csv', 'generate_transcript_pdf']

	def get_ipk(self, obj):
		return obj.get_ipk()
	get_ipk.short_description = 'IPK'

	def export_ipk_csv(self, request, queryset):
		import csv
		from django.http import HttpResponse

		response = HttpResponse(content_type='text/csv')
		response['Content-Disposition'] = 'attachment; filename="ipk_export.csv"'
		writer = csv.writer(response)
		writer.writerow(['nim', 'nama', 'ipk', 'angkatan', 'prodi'])
		for m in queryset:
			writer.writerow([m.nim, m.user.get_full_name() or m.user.username, m.get_ipk(), m.angkatan, m.prodi])
		return response
	export_ipk_csv.short_description = 'Export selected mahasiswa IPK to CSV'

	def generate_transcript_pdf(self, request, queryset):
		"""Admin action: generate transcript PDF for selected mahasiswa.

		- Single selection: return a PDF attachment for that student
		- Multiple selection: return a zip archive with PDFs per student
		"""
		if queryset.count() == 0:
			self.message_user(request, 'No mahasiswa selected.', level=messages.WARNING)
			return

		logo = getattr(settings, 'TRANSCRIPT_LOGO_PATH', None)
		if queryset.count() == 1:
			m = queryset.first()
			ctx = build_transcript_context(m, logo_path=logo)
			html = render_transcript_html(ctx)
			pdf = generate_transcript_pdf(html)
			resp = HttpResponse(pdf, content_type='application/pdf')
			resp['Content-Disposition'] = f'attachment; filename="transcript_{m.nim}.pdf"'
			return resp

		# multiple -> zip
		mem = io.BytesIO()
		with zipfile.ZipFile(mem, 'w') as zf:
			for m in queryset:
				ctx = build_transcript_context(m, logo_path=logo)
				html = render_transcript_html(ctx)
				pdf = generate_transcript_pdf(html)
				zf.writestr(f"transcript_{m.nim}.pdf", pdf)
		mem.seek(0)
		resp = HttpResponse(mem.read(), content_type='application/zip')
		resp['Content-Disposition'] = 'attachment; filename="transcripts.zip"'
		return resp

	generate_transcript_pdf.short_description = 'Generate transcript PDF for selected mahasiswa'


@admin.register(Matakuliah)
class MatakuliahAdmin(admin.ModelAdmin):
	list_display = ('kode', 'nama', 'sks', 'dosen')


@admin.register(JadwalKuliah)
class JadwalKuliahAdmin(admin.ModelAdmin):
	list_display = ('matakuliah', 'hari', 'jam_mulai', 'jam_selesai', 'ruangan', 'get_dosen')
	actions = ['detect_schedule_conflicts', 'recommend_alternatives_action']

	def detect_schedule_conflicts(self, request, queryset):
		"""Admin action to detect schedule conflicts for selected schedules (or all if none selected)."""
		# If user didn't select any, analyze all schedules
		if not queryset.exists():
			queryset = JadwalKuliah.objects.all()

		schedules = []
		for j in queryset:
			schedules.append({
				'id': j.pk,
				'hari': j.hari,
				'jam_mulai': j.jam_mulai,
				'jam_selesai': j.jam_selesai,
				'ruangan': j.ruangan,
				'dosen': j.dosen.nidn if j.dosen else None,
				'matakuliah': str(j.matakuliah),
			})

		conflicts = detect_schedule_conflict(schedules)
		if not conflicts:
			messages.success(request, 'No schedule conflicts detected.')
			return

		for c in conflicts:
			a = c['affected_schedules'][0]
			b = c['affected_schedules'][1]
			msg = (
				f"{c['type']}: {a.get('matakuliah')} (id:{a.get('id')}) "
				f"<-> {b.get('matakuliah')} (id:{b.get('id')}) on {a.get('hari')}"
			)
			messages.error(request, msg)

	detect_schedule_conflicts.short_description = 'Detect schedule conflicts (selected or all)'

	def get_dosen(self, obj):
		return obj.matakuliah.dosen if obj.matakuliah and obj.matakuliah.dosen else None
	get_dosen.short_description = 'Dosen'

	def recommend_alternatives_action(self, request, queryset):
		if queryset.count() != 1:
			self.message_user(request, 'Please select exactly one schedule to recommend alternatives for.', level=messages.ERROR)
			return
		jadwal = queryset.first()
		# redirect to admin view with jadwal id pre-filled
		from django.urls import reverse
		url = reverse('core:schedule_recommend') + f'?jadwal={jadwal.pk}'
		return HttpResponseRedirect(url)

	recommend_alternatives_action.short_description = 'Recommend alternatives for selected schedule'


@admin.register(Billing)
class BillingAdmin(admin.ModelAdmin):
	list_display = ('mahasiswa', 'semester', 'amount', 'due_date', 'status', 'created_at')
	list_filter = ('status', 'semester')
	search_fields = ('mahasiswa__nim', 'mahasiswa__user__username')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'billing', 'amount', 'method', 'status', 'created_at')
    list_filter = ('status', 'method')
    search_fields = ('transaction_id', 'billing__mahasiswa__nim')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
	list_display = ('subject', 'recipient_email', 'recipient', 'type', 'status', 'sent_at', 'created_at')
	list_filter = ('type', 'status', 'created_at')
	search_fields = ('subject', 'recipient_email', 'message')
