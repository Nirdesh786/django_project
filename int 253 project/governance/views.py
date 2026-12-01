import os
import json
import uuid
from datetime import datetime, timedelta
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, JsonResponse
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt

from governance.models import (
    UserProfile, MineSite, PitZone, ComplianceRegulation,
    IoTTelemetry, ComplianceViolation, AIVisionInspection,
    StatutoryAudit, EmergencyIncident, Worker, ESGEnvironmentalLog
)
from governance.ai_engine import (
    CoalMineHazardAI, CowardExplosibilityTriangle,
    GrahamsRatioSpontaneousCombustion, AIVisionInspector,
    StatutoryGovernanceScorer
)
from governance.simulator import MineTelemetrySimulator, seed_database
from governance.reports import generate_statutory_compliance_pdf, generate_dgms_form_iv_pdf
import csv


def dashboard_view(request):
    """
    Main Executive Smart Governance & Compliance Dashboard.
    """
    mines = MineSite.objects.all()
    if not mines.exists():
        seed_database()
        mines = MineSite.objects.all()

    primary_mine = mines.first()
    selected_mine_id = request.GET.get('mine')
    if selected_mine_id:
        selected_mine = MineSite.objects.filter(id=selected_mine_id).first() or primary_mine
    else:
        selected_mine = primary_mine

    governance_metrics = StatutoryGovernanceScorer.calculate_mine_governance(selected_mine)

    # Zones and latest readings
    zones = selected_mine.zones.all()
    latest_telemetries = []
    high_risk_zones = 0

    for z in zones:
        last_t = z.telemetry_logs.first()
        if last_t:
            latest_telemetries.append(last_t)
            if last_t.ai_hazard_score >= 60.0:
                high_risk_zones += 1

    # Recent Violations & Audits
    recent_violations = selected_mine.violations.exclude(status='VERIFIED_CLOSED')[:5]
    recent_audits = selected_mine.statutory_audits.all()[:3]
    active_incidents = selected_mine.emergency_incidents.filter(status__in=['ACTIVE_EMERGENCY', 'EVACUATION_IN_PROGRESS'])

    # Chart data: 24h gas trend for Zone 1 or high risk zone
    target_zone = zones.filter(current_safety_status__in=['WARNING_ALERT', 'CRITICAL_EVACUATE']).first() or zones.first()
    chart_logs = []
    if target_zone:
        chart_logs = list(target_zone.telemetry_logs.order_by('timestamp')[:20])

    chart_labels = [l.timestamp.strftime('%H:%M') for l in chart_logs]
    chart_ch4 = [l.methane_ch4 for l in chart_logs]
    chart_co = [l.carbon_monoxide_co for l in chart_logs]
    chart_hazard = [l.ai_hazard_score for l in chart_logs]

    context = {
        'selected_mine': selected_mine,
        'mines': mines,
        'governance': governance_metrics,
        'zones': zones,
        'latest_telemetries': latest_telemetries,
        'high_risk_zones': high_risk_zones,
        'recent_violations': recent_violations,
        'recent_audits': recent_audits,
        'active_incidents': active_incidents,
        'target_zone': target_zone,
        'chart_labels_json': json.dumps(chart_labels),
        'chart_ch4_json': json.dumps(chart_ch4),
        'chart_co_json': json.dumps(chart_co),
        'chart_hazard_json': json.dumps(chart_hazard),
    }
    return render(request, 'governance/dashboard.html', context)


def mine_detail_view(request, mine_id):
    """
    Detailed Mine Site Profile with Pits, Machinery, and Zone Breakdown.
    """
    mine = get_object_or_404(MineSite, id=mine_id)
    zones = mine.zones.all()
    governance = StatutoryGovernanceScorer.calculate_mine_governance(mine)
    workers_ug = mine.workers.filter(is_underground_now=True)
    violations = mine.violations.all()[:10]
    audits = mine.statutory_audits.all()
    esg = mine.esg_logs.first()

    context = {
        'mine': mine,
        'zones': zones,
        'governance': governance,
        'workers_ug': workers_ug,
        'violations': violations,
        'audits': audits,
        'esg': esg,
    }
    return render(request, 'governance/mine_detail.html', context)


def telemetry_live_view(request):
    """
    Live IoT Telemetry Monitoring Console & Simulation Ingestion.
    """
    selected_zone_id = request.GET.get('zone')
    zones = PitZone.objects.select_related('mine').all()

    if selected_zone_id:
        active_zone = get_object_or_404(PitZone, id=selected_zone_id)
    else:
        active_zone = zones.first()

    # Trigger Scenario if requested via POST
    if request.method == 'POST':
        scenario = request.POST.get('scenario', 'NORMAL')
        target_zone_id = request.POST.get('target_zone_id')
        if target_zone_id:
            target_zone = get_object_or_404(PitZone, id=target_zone_id)
        else:
            target_zone = active_zone

        telemetry = MineTelemetrySimulator.generate_reading_for_zone(target_zone, scenario)
        messages.success(request, f"Scenario '{scenario}' injected into {target_zone.name}! Telemetry evaluated by AI (Hazard Score: {telemetry.ai_hazard_score}%).")
        return redirect(f"/telemetry/?zone={target_zone.id}")

    # Latest 30 readings for this zone
    readings = active_zone.telemetry_logs.all()[:30] if active_zone else []
    latest_reading = readings[0] if len(readings) > 0 else None

    context = {
        'zones': zones,
        'active_zone': active_zone,
        'readings': readings,
        'latest_reading': latest_reading,
    }
    return render(request, 'governance/telemetry_live.html', context)


def api_telemetry_latest(request):
    """
    JSON API for dynamic AJAX live telemetry polling and chart refresh.
    """
    zone_id = request.GET.get('zone_id')
    if zone_id:
        zone = PitZone.objects.filter(id=zone_id).first()
    else:
        zone = PitZone.objects.first()

    if not zone:
        return JsonResponse({'error': 'No zone found'}, status=404)

    latest = zone.telemetry_logs.first()
    if not latest:
        # Generate on the fly
        latest = MineTelemetrySimulator.generate_reading_for_zone(zone, 'NORMAL')

    data = {
        'zone_id': zone.id,
        'zone_name': zone.name,
        'timestamp': latest.timestamp.strftime('%H:%M:%S'),
        'methane_ch4': latest.methane_ch4,
        'carbon_monoxide_co': latest.carbon_monoxide_co,
        'oxygen_o2': latest.oxygen_o2,
        'air_velocity_mps': latest.air_velocity_mps,
        'ambient_temp_c': latest.ambient_temp_c,
        'dust_pm10': latest.dust_pm10,
        'strata_vibration_mms': latest.strata_vibration_mms,
        'hydraulic_roof_pressure_bar': latest.hydraulic_roof_pressure_bar,
        'ai_hazard_score': latest.ai_hazard_score,
        'ai_hazard_level': latest.ai_hazard_level,
        'methane_risk_pct': latest.methane_explosion_risk_pct,
        'grahams_ratio': latest.grahams_ratio,
        'is_anomaly': latest.is_anomaly,
        'anomaly_reasons': latest.anomaly_reasons,
    }
    return JsonResponse(data)


def ai_predict_view(request):
    """
    Interactive AI Predictive Hazard Simulator:
    Allows engineers/inspectors to test sensor values against Coward Triangle, Graham's Ratio, and ML models.
    """
    ai = CoalMineHazardAI()

    # Default nominal values
    ch4 = float(request.POST.get('ch4', 0.35))
    co = float(request.POST.get('co', 12.0))
    o2 = float(request.POST.get('o2', 20.4))
    velocity = float(request.POST.get('velocity', 1.3))
    temp = float(request.POST.get('temp', 27.5))
    dust_pm10 = float(request.POST.get('dust_pm10', 75.0))
    vibration = float(request.POST.get('vibration', 0.8))
    roof_pressure = float(request.POST.get('roof_pressure', 185.0))

    prediction = ai.analyze_telemetry(
        ch4=ch4, co=co, o2=o2, velocity=velocity,
        temp=temp, dust_pm10=dust_pm10, vibration=vibration,
        roof_pressure=roof_pressure
    )

    context = {
        'ch4': ch4,
        'co': co,
        'o2': o2,
        'velocity': velocity,
        'temp': temp,
        'dust_pm10': dust_pm10,
        'vibration': vibration,
        'roof_pressure': roof_pressure,
        'prediction': prediction,
    }
    return render(request, 'governance/ai_predict.html', context)


def ai_vision_inspection_view(request):
    """
    Computer Vision PPE Compliance & Restricted Zone Inspection.
    """
    inspections = AIVisionInspection.objects.all()[:12]
    selected_inspection = inspections.first() if inspections.exists() else None

    if request.method == 'POST':
        action = request.POST.get('action')
        zone_id = request.POST.get('pit_zone')
        zone = PitZone.objects.filter(id=zone_id).first() or PitZone.objects.first()

        inspection_code = f"INS-AI-{uuid.uuid4().hex[:6].upper()}"

        # Target annotated path in media
        annotated_filename = f"annotated_{inspection_code}.jpg"
        raw_filename = f"raw_{inspection_code}.jpg"
        annotated_path = os.path.join(settings.MEDIA_ROOT, 'inspections', 'annotated', annotated_filename)
        raw_path = os.path.join(settings.MEDIA_ROOT, 'inspections', 'raw', raw_filename)
        os.makedirs(os.path.dirname(annotated_path), exist_ok=True)
        os.makedirs(os.path.dirname(raw_path), exist_ok=True)

        if action == 'upload' and 'image_file' in request.FILES:
            upload_img = request.FILES['image_file']
            with open(raw_path, 'wb+') as dest:
                for chunk in upload_img.chunks():
                    dest.write(chunk)
        else:
            # Generate synthetic mining camera feed
            syn_img = AIVisionInspector.generate_synthetic_mining_feed()
            syn_img.save(raw_path, 'JPEG')

        # Run AI Vision Inspector
        det_result = AIVisionInspector.process_inspection(raw_path, annotated_path)

        # Create record
        inspection = AIVisionInspection.objects.create(
            inspection_id=inspection_code,
            mine=zone.mine,
            pit_zone=zone,
            inspector=request.user if request.user.is_authenticated else None,
            inspection_type='PPE_COMPLIANCE',
            input_image=f'inspections/raw/{raw_filename}',
            annotated_image=f'inspections/annotated/{annotated_filename}',
            persons_detected=det_result['persons_detected'],
            helmets_detected=det_result['helmets_detected'],
            vests_detected=det_result['vests_detected'],
            boots_detected=det_result['boots_detected'],
            masks_detected=det_result['masks_detected'],
            violations_count=det_result['violations_count'],
            compliance_passed=det_result['compliance_passed'],
            ai_confidence_pct=det_result['ai_confidence_pct'],
            detection_metadata_json=json.dumps(det_result['detections'])
        )

        # If violations detected, automatically log statutory violation
        if det_result['violations_count'] > 0:
            reg = ComplianceRegulation.objects.filter(reg_code='CMR-2017-R194').first() or ComplianceRegulation.objects.first()
            ComplianceViolation.objects.create(
                violation_id=f"VIO-VIS-{uuid.uuid4().hex[:6].upper()}",
                mine=zone.mine,
                pit_zone=zone,
                regulation=reg,
                title=f"AI Vision: {det_result['violations_count']} Worker PPE Violations at {zone.name}",
                description=f"AI Computer Vision inspection detected missing safety helmets / high-vis vests during active shift. Confidence: {det_result['ai_confidence_pct']}%.",
                severity='HIGH' if det_result['violations_count'] >= 2 else 'MEDIUM',
                detected_source='AI_VISION_INSPECTOR',
                status='DETECTED',
                remediation_evidence_image=f'inspections/annotated/{annotated_filename}',
                fine_imposed=25000.0 * det_result['violations_count']
            )

        messages.success(request, f"AI Vision Inspection completed! {det_result['persons_detected']} workers scanned, {det_result['violations_count']} violations detected.")
        return redirect('ai_vision_inspection')

    zones = PitZone.objects.all()
    context = {
        'inspections': inspections,
        'selected_inspection': selected_inspection,
        'zones': zones,
    }
    return render(request, 'governance/ai_vision.html', context)


def compliance_violations_view(request):
    """
    Statutory Violations & CAPA (Corrective and Preventive Action) Management.
    """
    severity_filter = request.GET.get('severity')
    status_filter = request.GET.get('status')
    mine_filter = request.GET.get('mine')

    violations = ComplianceViolation.objects.select_related('mine', 'pit_zone', 'regulation', 'assigned_to').all()

    if severity_filter:
        violations = violations.filter(severity=severity_filter)
    if status_filter:
        violations = violations.filter(status=status_filter)
    if mine_filter:
        violations = violations.filter(mine_id=mine_filter)

    mines = MineSite.objects.all()
    regulations = ComplianceRegulation.objects.all()

    # Handle quick status update / CAPA assignment
    if request.method == 'POST':
        action = request.POST.get('action')
        violation_id = request.POST.get('violation_id')
        v = get_object_or_404(ComplianceViolation, violation_id=violation_id)

        if action == 'update_capa':
            new_status = request.POST.get('status')
            capa_plan = request.POST.get('corrective_action_plan')
            v.status = new_status
            v.corrective_action_plan = capa_plan
            if new_status == 'VERIFIED_CLOSED':
                v.closed_at = timezone.now()
                if request.user.is_authenticated:
                    v.closed_by = request.user
            v.save()
            messages.success(request, f"Violation {v.violation_id} updated to '{v.get_status_display()}'.")
            return redirect('compliance_violations')

    context = {
        'violations': violations,
        'mines': mines,
        'regulations': regulations,
        'severity_filter': severity_filter,
        'status_filter': status_filter,
        'mine_filter': mine_filter,
    }
    return render(request, 'governance/compliance_violations.html', context)


def statutory_audits_view(request):
    """
    DGMS and Statutory Regulatory Audits Registry.
    """
    audits = StatutoryAudit.objects.select_related('mine').all()
    mines = MineSite.objects.all()

    if request.method == 'POST':
        mine_id = request.POST.get('mine_id')
        agency = request.POST.get('agency', 'DGMS_DIRECTORATE')
        auditor_name = request.POST.get('auditor_name', 'Statutory Safety Inspector')
        designation = request.POST.get('designation', 'Deputy Director of Mines Safety')
        scheduled_date = request.POST.get('scheduled_date', timezone.now().date())

        audit_id = f"AUD-DGMS-{uuid.uuid4().hex[:6].upper()}"
        mine = get_object_or_404(MineSite, id=mine_id)

        # Compute realistic scores based on current mine state
        gov = StatutoryGovernanceScorer.calculate_mine_governance(mine)

        StatutoryAudit.objects.create(
            audit_id=audit_id,
            mine=mine,
            auditing_agency=agency,
            lead_auditor_name=auditor_name,
            auditor_designation=designation,
            scheduled_date=scheduled_date,
            conducted_date=timezone.now().date(),
            safety_compliance_score=gov['telemetry_safety_score'],
            environmental_compliance_score=gov['esg_score'],
            overall_governance_score=gov['overall_score'],
            grade_rating=gov['grade'],
            status='OFFICIALLY_CERTIFIED',
            executive_summary=f"Statutory audit performed by {auditor_name}. Mine safety systems, continuous telemetry, and emergency muster protocols evaluated against CMR 2017.",
            statutory_directives="1. Strict enforcement of flameproof machinery seals.\n2. Continuous water misting on conveyor transfer points."
        )
        messages.success(request, f"Statutory Audit {audit_id} scheduled and officially logged!")
        return redirect('statutory_audits')

    context = {
        'audits': audits,
        'mines': mines,
    }
    return render(request, 'governance/statutory_audits.html', context)


def download_audit_pdf_view(request, audit_id):
    """
    Generates and downloads official DGMS Statutory Compliance Certificate PDF.
    """
    audit = get_object_or_404(StatutoryAudit, audit_id=audit_id)
    pdf_buffer = generate_statutory_compliance_pdf(audit)

    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="DGMS_Compliance_Certificate_{audit.audit_id}.pdf"'
    return response


def emergency_incident_view(request):
    """
    Emergency SOS & Evacuation Command Center.
    """
    incidents = EmergencyIncident.objects.select_related('mine', 'pit_zone').all()
    active_incidents = incidents.filter(status__in=['ACTIVE_EMERGENCY', 'EVACUATION_IN_PROGRESS'])
    past_incidents = incidents.exclude(status__in=['ACTIVE_EMERGENCY', 'EVACUATION_IN_PROGRESS'])

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'trigger_manual_sos':
            zone_id = request.POST.get('pit_zone')
            inc_type = request.POST.get('incident_type', 'METHANE_SURGE_EXPLOSION_RISK')
            severity = request.POST.get('severity', 'LEVEL_3_CRITICAL_EVACUATION')
            zone = get_object_or_404(PitZone, id=zone_id)

            inc_code = f"INC-MAN-{uuid.uuid4().hex[:6].upper()}"
            EmergencyIncident.objects.create(
                incident_code=inc_code,
                mine=zone.mine,
                pit_zone=zone,
                incident_type=inc_type,
                severity=severity,
                status='ACTIVE_EMERGENCY',
                estimated_workers_in_zone=zone.assigned_workers.filter(is_underground_now=True).count() or 18,
                alarm_siren_triggered=True,
                ventilation_boost_engaged=True,
                dgms_notification_dispatched=True,
                incident_log=f"Manual Emergency SOS triggered by Safety Command Officer at {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}."
            )
            zone.current_safety_status = 'CRITICAL_EVACUATE'
            zone.save()
            messages.error(request, f"CRITICAL EMERGENCY SOS BROADCASTED for {zone.name}! Siren activated & DGMS notified.")
            return redirect('emergency_incidents')

        elif action == 'resolve_incident':
            inc_id = request.POST.get('incident_id')
            inc = get_object_or_404(EmergencyIncident, incident_code=inc_id)
            inc.status = 'ALL_CLEAR_RESOLVED'
            inc.resolved_at = timezone.now()
            inc.pit_zone.current_safety_status = 'NORMAL'
            inc.pit_zone.save()
            inc.save()
            messages.success(request, f"Emergency {inc.incident_code} marked as ALL CLEAR & RESOLVED.")
            return redirect('emergency_incidents')

    zones = PitZone.objects.all()
    context = {
        'active_incidents': active_incidents,
        'past_incidents': past_incidents,
        'zones': zones,
    }
    return render(request, 'governance/emergency_incidents.html', context)


def worker_roster_view(request):
    """
    Worker Safety, PME Health Records, and Underground Biometric Roster.
    """
    workers = Worker.objects.select_related('mine', 'assigned_zone').all()
    underground_workers = workers.filter(is_underground_now=True)
    pme_overdue_workers = workers.filter(pme_status__in=['OVERDUE_FOR_EXAM', 'PNEUMOCONIOSIS_SUSPECT'])

    context = {
        'workers': workers,
        'underground_workers': underground_workers,
        'pme_overdue_workers': pme_overdue_workers,
        'total_workers': workers.count(),
        'ug_count': underground_workers.count(),
        'overdue_count': pme_overdue_workers.count(),
    }
    return render(request, 'governance/worker_roster.html', context)


def esg_dashboard_view(request):
    """
    Environmental, Social & Corporate Governance (ESG) Mining Sustainability.
    """
    esg_logs = ESGEnvironmentalLog.objects.select_related('mine').all()
    primary_log = esg_logs.first()

    mines = MineSite.objects.all()
    context = {
        'esg_logs': esg_logs,
        'primary_log': primary_log,
        'mines': mines,
    }
    return render(request, 'governance/esg_dashboard.html', context)


def seed_demo_view(request):
    """
    Helper action to re-seed demo data and reset demonstration parameters.
    """
    seed_database()
    messages.success(request, "Realistic Demo Data Seeded! All mines, pits, regulations, workers, and historical telemetry initialized.")
    return redirect('dashboard')


def login_view(request):
    """User authentication view"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password. Demo accounts: admin / admin123 or safety_officer / safety123")
    else:
        form = AuthenticationForm()

    return render(request, 'governance/login.html', {'form': form})


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


def download_incident_form_iv_view(request, incident_code):
    """
    Generates and downloads official DGMS FORM IV-A (Notice of Accident or Dangerous Occurrence).
    """
    incident = get_object_or_404(EmergencyIncident, incident_code=incident_code)
    pdf_buffer = generate_dgms_form_iv_pdf(incident)

    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="DGMS_Form_IV_A_{incident.incident_code}.pdf"'
    return response


def export_telemetry_csv_view(request):
    """
    Exports IoT sensor telemetry records to CSV for statutory archives.
    """
    zone_id = request.GET.get('zone_id')
    telemetries = IoTTelemetry.objects.select_related('pit_zone', 'pit_zone__mine').all()
    if zone_id:
        telemetries = telemetries.filter(pit_zone_id=zone_id)
    telemetries = telemetries[:500]

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="CoalMine_Telemetry_Export.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Colliery Code', 'Colliery Name', 'Working District', 'Timestamp',
        'Methane CH4 (%)', 'Carbon Monoxide CO (ppm)', 'Oxygen O2 (%)',
        'Air Velocity (m/s)', 'Temp (C)', 'Relative Humidity (%)',
        'Dust PM10 (ug/m3)', 'Strata Vibration (mm/s)', 'Roof Pressure (bar)',
        'AI Hazard Score (0-100)', 'Hazard Level', 'Anomaly Detected', 'Statutory Breaches'
    ])

    for t in telemetries:
        writer.writerow([
            t.pit_zone.mine.code,
            t.pit_zone.mine.name,
            t.pit_zone.name,
            t.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            t.methane_ch4,
            t.carbon_monoxide_co,
            t.oxygen_o2,
            t.air_velocity_mps,
            t.ambient_temp_c,
            t.relative_humidity_pct,
            t.dust_pm10,
            t.strata_vibration_mms,
            t.hydraulic_roof_pressure_bar,
            t.ai_hazard_score,
            t.ai_hazard_level,
            'YES' if t.is_anomaly else 'NO',
            t.anomaly_reasons
        ])

    return response


def export_violations_csv_view(request):
    """
    Exports statutory violations to CSV format.
    """
    violations = ComplianceViolation.objects.select_related('mine', 'pit_zone', 'regulation', 'assigned_to').all()

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="DGMS_Statutory_Violations_Export.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Ticket ID', 'Colliery', 'Zone / Shaft', 'Regulation Code',
        'Statutory Body', 'Severity', 'Detected Source', 'Status',
        'Penalty Imposed (INR)', 'Reported At', 'Title', 'Description', 'CAPA Plan'
    ])

    for v in violations:
        writer.writerow([
            v.violation_id,
            v.mine.name,
            v.pit_zone.name if v.pit_zone else 'General Colliery',
            v.regulation.reg_code,
            v.regulation.statutory_body,
            v.get_severity_display(),
            v.get_detected_source_display(),
            v.get_status_display(),
            v.fine_imposed,
            v.reported_at.strftime('%Y-%m-%d %H:%M:%S'),
            v.title,
            v.description,
            v.corrective_action_plan
        ])

    return response


def mine_map_view(request):
    """
    Interactive 2D Spatial Layout of Underground Colliery & Sensor Nodes.
    """
    mines = MineSite.objects.all()
    selected_mine_id = request.GET.get('mine')
    if selected_mine_id:
        mine = MineSite.objects.filter(id=selected_mine_id).first() or mines.first()
    else:
        mine = mines.first()

    zones = mine.zones.all()
    context = {
        'mines': mines,
        'selected_mine': mine,
        'zones': zones,
    }
    return render(request, 'governance/mine_map.html', context)


@csrf_exempt
def api_copilot_query(request):
    """
    Statutory AI Safety Copilot API that answers questions on Coal Mines Regulations (CMR) 2017,
    Mines Act 1952, and live mine safety status.
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)

    try:
        body = json.loads(request.body.decode('utf-8'))
        query = body.get('query', '').strip()
    except Exception:
        query = request.POST.get('query', '').strip()

    if not query:
        return JsonResponse({'answer': 'Please provide a statutory safety or operational query.'})

    q_lower = query.lower()

    # Dynamic knowledge matching against CMR 2017 & Indian Mines Act 1952
    if 'methane' in q_lower or 'ch4' in q_lower or 'gas limit' in q_lower:
        answer = (
            "**DGMS Coal Mines Regulations (CMR) 2017 — Regulation 160 (Inflammable Gas Standards):**\n\n"
            "1. **Working Faces:** Inflammable gas concentration shall NOT exceed **0.75%** in the general body of return air from any ventilating district.\n"
            "2. **General Body Underground:** Gas shall NOT exceed **1.25%** at any place underground.\n"
            "3. **Mandatory Action:** If Methane reaches **1.25%**, the competent supervisor must immediately:\n"
            "   - Cut off electrical power supply at the surface substation.\n"
            "   - Order immediate withdrawal of all personnel from the affected section.\n"
            "   - Erect warning fences and notify the Colliery Manager and Regional Inspector of Mines."
        )
    elif 'ventilation' in q_lower or 'air velocity' in q_lower or 'oxygen' in q_lower or 'o2' in q_lower:
        answer = (
            "**DGMS CMR 2017 — Regulation 153 (Standard of Ventilation):**\n\n"
            "1. **Oxygen Requirement:** The air in every working place shall contain NOT less than **19.5% Oxygen** by volume.\n"
            "2. **Carbon Dioxide Limit:** Carbon Dioxide ($CO_2$) shall NOT exceed **0.5%** by volume.\n"
            "3. **Airflow Velocity:** Air velocity along the coal face shall NOT be less than **0.5 m/s** to prevent deadly gas stratification.\n"
            "4. **Volume per Worker:** Continuous mechanical ventilation must supply not less than **6 cubic meters per minute** per person employed underground."
        )
    elif 'graham' in q_lower or 'spontaneous' in q_lower or 'fire' in q_lower or 'heating' in q_lower:
        answer = (
            "**Subterranean Spontaneous Combustion & Graham's Ratio (CMR 2017 Reg 138):**\n\n"
            "$$\\text{Graham's Ratio } (G) = \\frac{100 \\times [CO \\%]}{0.265 \\times [N_2 \\%] - [O_2 \\%]}$$\n\n"
            "- **G < 0.4:** Normal subsurface conditions (inert coal seam).\n"
            "- **0.4 to 0.5:** Advisory check for slight subsurface oxidation.\n"
            "- **0.5 to 1.0:** Definite spontaneous heating underway in old goaf/pillars.\n"
            "- **1.0 to 2.0:** Serious heating / impending flame development.\n"
            "- **G > 2.0:** Active subterranean fire in progress — seal off district immediately."
        )
    elif 'roof' in q_lower or 'strata' in q_lower or 'support' in q_lower or 'ssr' in q_lower:
        answer = (
            "**Strata Control & Systematic Support Rules (SSR) — CMR 2017 Reg 142:**\n\n"
            "1. **Support Density:** Resin-grouted roof bolts must achieve an anchorage capacity of not less than **10 tonnes** within 30 minutes.\n"
            "2. **Hydraulic Powered Props:** Operating line pressure must be maintained at **$\\ge 150$ bar**.\n"
            "3. **Micro-seismic Vibration:** Peak Particle Velocity (PPV) from blasting must remain below **5.0 mm/s** near permanent underground roadways to avoid rockbursts."
        )
    elif 'ppe' in q_lower or 'helmet' in q_lower or 'vest' in q_lower:
        answer = (
            "**Mandatory Personal Protective Equipment (PPE) — CMR 2017 Reg 194:**\n\n"
            "No person is permitted underground without:\n"
            "1. DGMS-approved **Safety Helmet** with integrated LED miner's cap-lamp bracket.\n"
            "2. **Fluorescent High-Visibility Reflective Vest** (visible up to 100m in low light).\n"
            "3. **Steel-Toed Safety Boots** with puncture-resistant sole.\n"
            "4. **Particulate Dust Respirator Mask** (N95 or higher filtration for coal dust).\n"
            "5. Certified self-rescuer respirator unit within arm's reach."
        )
    elif 'pme' in q_lower or 'medical' in q_lower or 'health' in q_lower:
        answer = (
            "**Occupational Health & Periodic Medical Examination (PME) — Mines Rules 1955:**\n\n"
            "1. Every person employed in a coal mine must undergo a statutory **PME every 5 years** (or every 3 years for workers over 45 years of age).\n"
            "2. Mandates high-resolution **Chest X-Ray** classified according to ILO standards for early detection of Coal Workers' Pneumoconiosis (CWP).\n"
            "3. Mandates annual audiometry screening for workers exposed to noise $>85\\text{ dBA}$."
        )
    elif 'status' in q_lower or 'current' in q_lower or 'mines' in q_lower:
        mines_count = MineSite.objects.count()
        active_viols = ComplianceViolation.objects.exclude(status='VERIFIED_CLOSED').count()
        emergencies = EmergencyIncident.objects.filter(status='ACTIVE_EMERGENCY').count()
        answer = (
            f"**MineGuard AI Live Colliery Telemetry Summary:**\n\n"
            f"- **Collieries Monitored:** {mines_count} active mine sites.\n"
            f"- **Active Emergency Alerts:** {emergencies} active alerts.\n"
            f"- **Open Statutory Violations:** {active_viols} open CAPA tickets.\n"
            f"- **Automated Safety Status:** Continuous multi-gas AI telemetry stream active at 3-second polling intervals."
        )
    else:
        answer = (
            f"**MineGuard AI Statutory Guidance for '{query}':**\n\n"
            "Under the **Mines Act 1952** and **Coal Mines Regulations (CMR) 2017**, colliery operations require strict adherence to statutory safety limits, continuous multi-gas sensor surveillance, and daily inspection records signed by the statutory Mining Sirdar and Overman.\n\n"
            "*Key DGMS References:* CMR-2017 Reg 160 (Methane), Reg 153 (Ventilation), Reg 142 (Roof Support), Reg 138 (Spontaneous Combustion), and Reg 194 (PPE Compliance)."
        )

    return JsonResponse({
        'query': query,
        'answer': answer,
        'timestamp': timezone.now().strftime('%H:%M:%S')
    })

