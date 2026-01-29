from io import BytesIO
from datetime import date, timedelta
from django.http import FileResponse, JsonResponse
from django.conf import settings
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import *
from .serializers import *
from .permissions import IsStaffOrReadOnly

# Import ReportLab for PDF generation
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib.enums import TA_CENTER
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib import colors
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus.flowables import HRFlowable
    import os

    REPORTLAB_AVAILABLE = True

    # Register DejaVu fonts for Cyrillic support
    try:
        fonts_dir = settings.FONTS_DIR
        if os.path.exists(fonts_dir):
            dejavu_path = os.path.join(fonts_dir, 'DejaVuSans.ttf')
            dejavu_bold_path = os.path.join(fonts_dir, 'DejaVuSans-Bold.ttf')

            if os.path.exists(dejavu_path):
                pdfmetrics.registerFont(TTFont('DejaVuSans', dejavu_path))
                FONT_NAME = 'DejaVuSans'
            else:
                FONT_NAME = 'Helvetica'

            if os.path.exists(dejavu_bold_path):
                pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', dejavu_bold_path))
                FONT_NAME_BOLD = 'DejaVuSans-Bold'
            else:
                FONT_NAME_BOLD = 'Helvetica-Bold'
        else:
            FONT_NAME = 'Helvetica'
            FONT_NAME_BOLD = 'Helvetica-Bold'
    except Exception as e:
        print(f"Font loading error: {e}")
        FONT_NAME = 'Helvetica'
        FONT_NAME_BOLD = 'Helvetica-Bold'

except ImportError:
    REPORTLAB_AVAILABLE = False
    FONT_NAME = 'Helvetica'
    FONT_NAME_BOLD = 'Helvetica-Bold'


def jwt_authenticate(request):
    """Authenticate user using JWT token"""
    jwt_auth = JWTAuthentication()
    user_auth_tuple = jwt_auth.authenticate(request)

    if user_auth_tuple is None:
        raise AuthenticationFailed('Authentication credentials were not provided.')

    user, token = user_auth_tuple
    return user


# ViewSets
class BaseViewSet(viewsets.ModelViewSet):
    """Base viewset with common permission"""
    permission_classes = [IsStaffOrReadOnly]


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom JWT token view"""
    serializer_class = CustomTokenObtainPairSerializer


class TrainerListViewSet(BaseViewSet):
    """Trainer viewset"""
    queryset = Trainer.objects.all()
    serializer_class = TrainerSerializer


class HallViewSet(BaseViewSet):
    """Hall viewset"""
    queryset = Hall.objects.all()
    serializer_class = HallSerializer


class ClientViewSet(BaseViewSet):
    """Client viewset"""
    queryset = Client.objects.all()
    serializer_class = ClientSerializer


class MembershipViewSet(BaseViewSet):
    """Membership viewset"""
    queryset = Membership.objects.all()
    serializer_class = MembershipSerializer


class MembershipTypeViewSet(BaseViewSet):
    """Membership type viewset"""
    queryset = MembershipType.objects.all()
    serializer_class = MembershipTypeSerializer


class AttendanceViewSet(BaseViewSet):
    """Attendance viewset"""
    queryset = Attendance.objects.all()
    serializer_class = AttendanceSerializer


class TrainingViewSet(BaseViewSet):
    """Training viewset"""
    queryset = Training.objects.all()
    serializer_class = TrainingSerializer

    @action(detail=True, methods=['post'])
    def register_client(self, request, pk=None):
        """Register client for training with capacity check"""
        training = self.get_object()
        client_id = request.data.get('client_id')

        if training.attendance_set.count() >= training.max_clients:
            return Response(
                {'error': 'Мест больше нет'},
                status=status.HTTP_400_BAD_REQUEST
            )

        Attendance.objects.create(
            client_id=client_id,
            training=training,
            status='Записан'
        )
        return Response(
            {'status': 'Клиент записан'},
            status=status.HTTP_201_CREATED
        )


class PaymentViewSet(BaseViewSet):
    """Payment viewset"""
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer


# PDF Report Helper Functions
def get_custom_styles():
    """Get custom styles for PDF reports"""
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name='CustomTitle',
        parent=styles['Heading1'],
        fontName=FONT_NAME_BOLD,
        fontSize=24,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=10,
        alignment=TA_CENTER,
        leading=28
    ))

    styles.add(ParagraphStyle(
        name='CustomSubtitle',
        parent=styles['Normal'],
        fontName=FONT_NAME,
        fontSize=10,
        textColor=colors.HexColor('#7f8c8d'),
        spaceAfter=20,
        alignment=TA_CENTER
    ))

    styles.add(ParagraphStyle(
        name='SectionHeader',
        parent=styles['Heading2'],
        fontName=FONT_NAME_BOLD,
        fontSize=14,
        textColor=colors.HexColor('#27ae60'),
        spaceBefore=15,
        spaceAfter=10,
        leading=16
    ))

    styles.add(ParagraphStyle(
        name='SummaryText',
        parent=styles['Normal'],
        fontName=FONT_NAME,
        fontSize=11,
        textColor=colors.HexColor('#2c3e50'),
        spaceBefore=5,
        spaceAfter=5,
        leading=14
    ))

    styles.add(ParagraphStyle(
        name='CustomNormal',
        parent=styles['Normal'],
        fontName=FONT_NAME,
        fontSize=10,
        leading=12
    ))

    return styles


def create_report_header(elements, title, subtitle, styles):
    """Create report header"""
    elements.append(Paragraph(title, styles['CustomTitle']))
    elements.append(Paragraph(subtitle, styles['CustomSubtitle']))
    elements.append(HRFlowable(
        width="100%",
        thickness=2,
        color=colors.HexColor('#27ae60'),
        spaceBefore=5,
        spaceAfter=15
    ))


def create_summary_box(elements, summary_items, styles):
    """Create summary box"""
    data = []
    for item in summary_items:
        data.append([
            Paragraph(f"<b>{item['label']}:</b>", styles['SummaryText']),
            Paragraph(str(item['value']), styles['SummaryText'])
        ])

    table = Table(data, colWidths=[8 * cm, 8 * cm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8f9fa')),
        ('FONTNAME', (0, 0), (-1, -1), FONT_NAME),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
        ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ('RIGHTPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 0.5 * cm))


def create_data_table(headers, rows, col_widths):
    """Create data table"""
    table = Table([headers] + rows, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), FONT_NAME_BOLD),
        ('FONTNAME', (0, 1), (-1, -1), FONT_NAME),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [
            colors.white, colors.HexColor('#f8f9fa')
        ]),
        ('LEFTPADDING', (0, 0), (-1, -1), 5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 5),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))

    return table


def create_pdf_document(title, subtitle, summary, headers, rows, col_widths):
    """Create PDF document"""
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=1.5 * cm,
        rightMargin=1.5 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=title
    )

    styles = get_custom_styles()
    elements = []

    create_report_header(elements, title, subtitle, styles)

    if summary:
        create_summary_box(elements, summary, styles)

    elements.append(Paragraph("Детализация", styles['SectionHeader']))
    elements.append(Spacer(1, 0.3 * cm))

    elements.append(create_data_table(headers, rows, col_widths))

    elements.append(Spacer(1, 1 * cm))
    elements.append(Paragraph(
        f"Отчёт сформирован автоматически • {date.today().strftime('%d.%m.%Y')}",
        ParagraphStyle(
            'Footer',
            parent=styles['CustomNormal'],
            fontSize=8,
            textColor=colors.HexColor('#95a5a6'),
            alignment=TA_CENTER
        )
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer


# Report Views
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def revenue_report(request):
    """Revenue report"""
    if not REPORTLAB_AVAILABLE:
        return JsonResponse(
            {'error': 'ReportLab not installed'},
            status=500
        )

    try:
        payments = Payment.objects.select_related('client').order_by('-payment_date')
        total = sum(float(p.amount) for p in payments)

        summary = [
            {'label': 'Общая выручка', 'value': f"{total:,.2f} ₽"},
            {'label': 'Всего платежей', 'value': payments.count()}
        ]

        headers = ['Дата', 'Клиент', 'Сумма', 'Тип оплаты']
        rows = [[
            p.payment_date.strftime('%d.%m.%Y %H:%M'),
            f"{p.client.surname} {p.client.name}",
            f"{float(p.amount):,.2f} ₽",
            p.get_payment_type_display()
        ] for p in payments]

        pdf = create_pdf_document(
            title="ФИНАНСОВЫЙ ОТЧЁТ",
            subtitle=f"Дата формирования: {date.today().strftime('%d.%m.%Y')}",
            summary=summary,
            headers=headers,
            rows=rows,
            col_widths=[4 * cm, 5 * cm, 3 * cm, 4 * cm]
        )

        return FileResponse(
            pdf,
            as_attachment=True,
            filename='revenue_report.pdf',
            content_type='application/pdf'
        )

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def attendance_report(request):
    """Attendance report"""
    if not REPORTLAB_AVAILABLE:
        return JsonResponse(
            {'error': 'ReportLab not installed'},
            status=500
        )

    try:
        attendances = Attendance.objects.select_related(
            'client', 'training', 'training__trainer', 'training__training_type'
        ).filter(status='Посетил').order_by('-training__date_time')

        summary_items = [
            {'label': 'Всего посещений', 'value': attendances.count()},
            {'label': 'Период', 'value': 'Все время'}
        ]

        headers = ['Дата', 'Клиент', 'Тренировка', 'Тренер']
        data_rows = []

        for a in attendances:
            data_rows.append([
                a.training.date_time.strftime('%d.%m.%Y %H:%M'),
                f"{a.client.surname} {a.client.name}",
                a.training.training_type.name,
                f"{a.training.trainer.surname} {a.training.trainer.name}"
            ])

        col_widths = [4 * cm, 4.5 * cm, 4 * cm, 4.5 * cm]

        pdf = create_pdf_document(
            title="ОТЧЁТ ПО ПОСЕЩАЕМОСТИ",
            subtitle=f"Дата формирования: {date.today().strftime('%d.%m.%Y')}",
            summary=summary_items,
            headers=headers,
            rows=data_rows,
            col_widths=col_widths
        )

        return FileResponse(
            pdf,
            as_attachment=True,
            filename='attendance_report.pdf',
            content_type='application/pdf'
        )

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def trainer_performance_report(request):
    """Trainer performance report"""
    if not REPORTLAB_AVAILABLE:
        return JsonResponse(
            {'error': 'ReportLab not installed'},
            status=500
        )

    try:
        from django.db.models import Count

        trainers = Trainer.objects.annotate(
            training_count=Count('training')
        ).order_by('-training_count')

        summary_items = [
            {'label': 'Всего тренеров', 'value': trainers.count()},
            {'label': 'Всего тренировок', 'value': Training.objects.count()}
        ]

        headers = ['Тренер', 'Специализация', 'Кол-во тренировок']
        data_rows = []

        for trainer in trainers:
            data_rows.append([
                f"{trainer.surname} {trainer.name}",
                trainer.specialization,
                str(trainer.training_count)
            ])

        col_widths = [6 * cm, 6 * cm, 4 * cm]

        pdf = create_pdf_document(
            title="ОТЧЁТ ПО ТРЕНЕРАМ",
            subtitle=f"Дата формирования: {date.today().strftime('%d.%m.%Y')}",
            summary=summary_items,
            headers=headers,
            rows=data_rows,
            col_widths=col_widths
        )

        return FileResponse(
            pdf,
            as_attachment=True,
            filename='trainer_performance_report.pdf',
            content_type='application/pdf'
        )

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def expiring_memberships_report(request):
    """Expiring memberships report"""
    if not REPORTLAB_AVAILABLE:
        return JsonResponse(
            {'error': 'ReportLab not installed'},
            status=500
        )

    try:
        # Memberships expiring in next 7 days
        today = date.today()
        next_week = today + timedelta(days=7)

        memberships = Membership.objects.select_related(
            'client', 'type'
        ).filter(
            end_date__gte=today,
            end_date__lte=next_week,
            status='Активен'
        ).order_by('end_date')

        summary_items = [
            {'label': 'Истекающих абонементов', 'value': memberships.count()},
            {'label': 'Период', 'value': 'Ближайшие 7 дней'}
        ]

        headers = ['Клиент', 'Тип абонемента', 'Дата окончания', 'Осталось дней']
        data_rows = []

        for m in memberships:
            days_left = (m.end_date - today).days
            data_rows.append([
                f"{m.client.surname} {m.client.name}",
                m.type.name,
                m.end_date.strftime('%d.%m.%Y'),
                str(days_left)
            ])

        col_widths = [5 * cm, 5 * cm, 3 * cm, 3 * cm]

        pdf = create_pdf_document(
            title="ИСТЕКАЮЩИЕ АБОНЕМЕНТЫ",
            subtitle=f"Дата формирования: {date.today().strftime('%d.%m.%Y')}",
            summary=summary_items,
            headers=headers,
            rows=data_rows,
            col_widths=col_widths
        )

        return FileResponse(
            pdf,
            as_attachment=True,
            filename='expiring_memberships_report.pdf',
            content_type='application/pdf'
        )

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)