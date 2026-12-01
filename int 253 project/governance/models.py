from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import uuid

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('DGMS_INSPECTOR', 'Directorate General of Mines Safety (DGMS) Inspector'),
        ('MINE_AGENT', 'Colliery General Manager / Mine Agent'),
        ('SAFETY_OFFICER', 'Colliery Safety Officer'),
        ('VENTILATION_OFFICER', 'Ventilation & Gas Officer'),
        ('ENVIRONMENT_OFFICER', 'Environmental / ESG Officer'),
        ('MINING_SIRDAR', 'Mining Sirdar / Shift Supervisor'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=30, choices=ROLE_CHOICES, default='SAFETY_OFFICER')
    badge_number = models.CharField(max_length=50, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    department = models.CharField(max_length=100, default='Mine Safety & Compliance')
    assigned_mine = models.ForeignKey('MineSite', on_delete=models.SET_NULL, null=True, blank=True, related_name='officers')

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.get_role_display()})"


class MineSite(models.Model):
    TYPE_CHOICES = [
        ('UNDERGROUND', 'Underground Mine (Deep Seams)'),
        ('OPENCAST', 'Opencast Mine (Surface Extraction)'),
        ('MIXED', 'Combined Underground & Opencast Complex'),
    ]

    STATUS_CHOICES = [
        ('ACTIVE', 'Operational - Full Clearance'),
        ('INSPECTION_PENDING', 'Under Statutory Inspection'),
        ('STOP_WORK_NOTICE', 'Stop-Work Notice Issued (DGMS Sec 22)'),
        ('MAINTENANCE', 'Safety Maintenance Shutdown'),
    ]

    name = models.CharField(max_length=150)
    code = models.CharField(max_length=50, unique=True)
    subsidiary = models.CharField(max_length=150, default='Coal India Limited (CIL)')
    location = models.CharField(max_length=150)
    state = models.CharField(max_length=100)
    mine_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='UNDERGROUND')
    statutory_license_number = models.CharField(max_length=100)
    dgms_zone = models.CharField(max_length=100, default='Eastern Directorate Zone')
    total_area_hectares = models.FloatField(default=450.0)
    approved_depth_meters = models.IntegerField(default=350)
    annual_target_tonnes = models.FloatField(default=1200000.0)
    actual_production_tonnes = models.FloatField(default=890000.0)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='ACTIVE')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} [{self.code}]"

    @property
    def active_violations_count(self):
        return self.violations.exclude(status='VERIFIED_CLOSED').count()

    @property
    def critical_violations_count(self):
        return self.violations.filter(severity='CRITICAL_STOP_WORK').exclude(status='VERIFIED_CLOSED').count()

    @property
    def underground_worker_count(self):
        return self.workers.filter(is_underground_now=True).count()


class PitZone(models.Model):
    ZONE_TYPES = [
        ('UNDERGROUND_SEAM', 'Active Working Seam / Face'),
        ('MAIN_SHAFT', 'Shaft & Incline Transport Hub'),
        ('VENTILATION_DISTRICT', 'Ventilation Return & Airway'),
        ('HAUL_ROAD', 'Heavy Haulage Transportation Road'),
        ('OVERBURDEN_DUMP', 'Overburden (OB) Rock Dump Area'),
        ('BLASTING_ZONE', 'Heavy Blasting & Magazine Perimeter'),
        ('COAL_PREPARATION_PLANT', 'Coal Handling & Washery Plant'),
    ]

    SAFETY_STATUS = [
        ('NORMAL', 'Normal Operation'),
        ('ADVISORY', 'Advisory Precaution'),
        ('WARNING_ALERT', 'Elevated Warning Alert'),
        ('CRITICAL_EVACUATE', 'Critical Hazard - Evacuate Zone'),
    ]

    mine = models.ForeignKey(MineSite, on_delete=models.CASCADE, related_name='zones')
    name = models.CharField(max_length=120)
    zone_code = models.CharField(max_length=50)
    zone_category = models.CharField(max_length=30, choices=ZONE_TYPES, default='UNDERGROUND_SEAM')
    depth_meters = models.FloatField(default=120.0)
    max_worker_capacity = models.IntegerField(default=50)
    is_blasting_active = models.BooleanField(default=False)
    ventilation_fan_rpm = models.IntegerField(default=1450)
    water_sprinklers_active = models.BooleanField(default=True)
    current_safety_status = models.CharField(max_length=30, choices=SAFETY_STATUS, default='NORMAL')
    last_hazard_index = models.FloatField(default=12.5)
    last_telemetry_update = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.mine.code} - {self.name} ({self.zone_code})"


class ComplianceRegulation(models.Model):
    AUTHORITY_CHOICES = [
        ('DGMS', 'Directorate General of Mines Safety (DGMS)'),
        ('CPCB', 'Central Pollution Control Board (CPCB)'),
        ('SPCB', 'State Pollution Control Board (SPCB)'),
        ('MOEFCC', 'Ministry of Environment, Forest & Climate Change'),
        ('MINES_ACT_1952', 'Mines Act, 1952 (Statutory Act)'),
        ('PESO', 'Petroleum and Explosives Safety Organization (PESO)'),
    ]

    CATEGORY_CHOICES = [
        ('MINE_SAFETY', 'Underground Safety & Explosion Prevention'),
        ('VENTILATION_GAS', 'Airflow & Hazardous Gas Thresholds'),
        ('ROOF_SUPPORT', 'Strata Control & Roof Support Rules'),
        ('ENVIRONMENT_AIR_WATER', 'Air/Water Pollution & Dust Suppression'),
        ('WORKER_HEALTH', 'Occupational Health & PME Mandates'),
        ('BLASTING_EXPLOSIVES', 'Explosives Storage & Controlled Blasting'),
    ]

    reg_code = models.CharField(max_length=60, unique=True)
    title = models.CharField(max_length=200)
    statutory_body = models.CharField(max_length=30, choices=AUTHORITY_CHOICES, default='DGMS')
    compliance_area = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default='VENTILATION_GAS')
    standard_description = models.TextField()
    threshold_limits_text = models.CharField(max_length=255)
    statutory_penalty_amount = models.DecimalField(max_digits=12, decimal_places=2, default=50000.00)
    stop_work_mandate = models.BooleanField(default=False, help_text="Triggers immediate statutory work stoppage if violated")

    def __str__(self):
        return f"[{self.reg_code}] {self.title}"


class IoTTelemetry(models.Model):
    ALERT_CHOICES = [
        ('SAFE', 'Safe / Normal Parameters'),
        ('ELEVATED', 'Elevated Advisory Threshold'),
        ('HIGH_RISK', 'High Risk - Safety Officer Alert'),
        ('CRITICAL_EVACUATION', 'Critical Emergency - Stop Work & Evacuate'),
    ]

    pit_zone = models.ForeignKey(PitZone, on_delete=models.CASCADE, related_name='telemetry_logs')
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)

    # Primary Gas Sensors
    methane_ch4 = models.FloatField(help_text="Methane concentration percentage (%) - CMR 2017 Max: 0.75% active face, 1.25% cut power")
    carbon_monoxide_co = models.FloatField(help_text="Carbon Monoxide in parts per million (ppm) - Warning > 25 ppm, Fire > 50 ppm")
    oxygen_o2 = models.FloatField(help_text="Oxygen concentration percentage (%) - Minimum Statutory: 19.5%")
    carbon_dioxide_co2 = models.FloatField(default=0.04, help_text="Carbon Dioxide percentage (%)")

    # Airflow & Atmospheric Conditions
    air_velocity_mps = models.FloatField(help_text="Ventilation air velocity (m/s) - Statutory min: 0.5 to 1.5 m/s")
    ambient_temp_c = models.FloatField(help_text="Air dry-bulb temperature (°C)")
    relative_humidity_pct = models.FloatField(help_text="Relative humidity percentage (%)")

    # Particulate & Acoustic Pollution
    dust_pm25 = models.FloatField(help_text="Respirable fine dust PM2.5 in ug/m3")
    dust_pm10 = models.FloatField(help_text="Respirable coal dust PM10 in ug/m3 - CPCB Norm: <100 ug/m3")
    noise_db = models.FloatField(help_text="Ambient noise level in dBA - Statutory 8h Limit: 85 dBA")

    # Geotechnical & Roof Strata Mechanics
    strata_vibration_mms = models.FloatField(help_text="Peak particle velocity (PPV) in mm/s from micro-seismic geophones")
    hydraulic_roof_pressure_bar = models.FloatField(default=180.0, help_text="Load on hydraulic powered roof supports in bar")

    # AI Computed Hazard Predictions
    ai_hazard_score = models.FloatField(default=5.0, help_text="Composite AI Risk Rating from 0 to 100")
    ai_hazard_level = models.CharField(max_length=25, choices=ALERT_CHOICES, default='SAFE')
    methane_explosion_risk_pct = models.FloatField(default=1.2, help_text="Explosive gas mixture probability via Coward Triangle")
    grahams_ratio = models.FloatField(default=0.08, help_text="Graham's Index for spontaneous combustion")
    is_anomaly = models.BooleanField(default=False)
    anomaly_reasons = models.TextField(blank=True)

    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['pit_zone', '-timestamp']),
        ]

    def __str__(self):
        return f"{self.pit_zone.name} @ {self.timestamp.strftime('%H:%M:%S')} - Hazard: {self.ai_hazard_score:.1f}"


class ComplianceViolation(models.Model):
    SEVERITY_CHOICES = [
        ('LOW', 'Low Severity - Advisory Remediation (30 Days)'),
        ('MEDIUM', 'Medium Severity - Action Required (7 Days)'),
        ('HIGH', 'High Severity - Urgent CAPA Mandated (24 Hours)'),
        ('CRITICAL_STOP_WORK', 'Critical - Statutory Work Stoppage Order (Immediate)'),
    ]

    SOURCE_CHOICES = [
        ('AI_SENSOR_STREAM', 'AI Continuous IoT Sensor Telemetry Stream'),
        ('AI_VISION_INSPECTOR', 'AI Computer Vision Camera Inspection'),
        ('DGMS_STATUTORY_AUDIT', 'DGMS Official Safety Audit Inspection'),
        ('SUPERVISOR_MANUAL_REPORT', 'Shift Overman / Sirdar Incident Report'),
    ]

    STATUS_CHOICES = [
        ('DETECTED', 'Violation Detected / Logged'),
        ('ACKNOWLEDGED', 'Acknowledged by Mine Safety Officer'),
        ('CAPA_ASSIGNED', 'Corrective & Preventive Action (CAPA) Assigned'),
        ('REMEDIATION_SUBMITTED', 'Remediation Submitted for Statutory Review'),
        ('VERIFIED_CLOSED', 'Remediation Verified & Ticket Closed'),
    ]

    violation_id = models.CharField(max_length=50, unique=True)
    mine = models.ForeignKey(MineSite, on_delete=models.CASCADE, related_name='violations')
    pit_zone = models.ForeignKey(PitZone, on_delete=models.SET_NULL, null=True, blank=True, related_name='violations')
    regulation = models.ForeignKey(ComplianceRegulation, on_delete=models.CASCADE, related_name='violations')
    title = models.CharField(max_length=200)
    description = models.TextField()
    severity = models.CharField(max_length=30, choices=SEVERITY_CHOICES, default='MEDIUM')
    detected_source = models.CharField(max_length=30, choices=SOURCE_CHOICES, default='AI_SENSOR_STREAM')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='DETECTED')
    reported_at = models.DateTimeField(default=timezone.now)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_violations')
    fine_imposed = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    corrective_action_plan = models.TextField(blank=True)
    remediation_evidence_image = models.ImageField(upload_to='violations/', blank=True, null=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    closed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='closed_violations')

    class Meta:
        ordering = ['-reported_at']

    def __str__(self):
        return f"[{self.violation_id}] {self.title} ({self.get_severity_display()})"


class AIVisionInspection(models.Model):
    INSPECTION_TYPES = [
        ('PPE_COMPLIANCE', 'Mandatory Worker PPE Compliance (Helmet, Vest, Boots, Mask)'),
        ('HAZARD_ZONE_INTRUSION', 'Restricted Hazard & Blasting Zone Intrusion Detection'),
        ('DUST_SUPPRESSION_MONITOR', 'Haul Road Water Sprinklers & Mist Dust Suppression'),
    ]

    inspection_id = models.CharField(max_length=50, unique=True)
    mine = models.ForeignKey(MineSite, on_delete=models.CASCADE, related_name='vision_inspections')
    pit_zone = models.ForeignKey(PitZone, on_delete=models.CASCADE, related_name='vision_inspections')
    inspector = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    inspection_type = models.CharField(max_length=35, choices=INSPECTION_TYPES, default='PPE_COMPLIANCE')
    input_image = models.ImageField(upload_to='inspections/raw/')
    annotated_image = models.ImageField(upload_to='inspections/annotated/', blank=True, null=True)
    inspected_at = models.DateTimeField(default=timezone.now)

    # Detection Breakdown
    persons_detected = models.IntegerField(default=0)
    helmets_detected = models.IntegerField(default=0)
    vests_detected = models.IntegerField(default=0)
    boots_detected = models.IntegerField(default=0)
    masks_detected = models.IntegerField(default=0)
    violations_count = models.IntegerField(default=0)
    compliance_passed = models.BooleanField(default=True)
    ai_confidence_pct = models.FloatField(default=95.0)
    detection_metadata_json = models.TextField(blank=True)

    class Meta:
        ordering = ['-inspected_at']

    def __str__(self):
        status = "COMPLIANT" if self.compliance_passed else f"{self.violations_count} VIOLATIONS"
        return f"{self.inspection_id} - {self.get_inspection_type_display()} [{status}]"


class StatutoryAudit(models.Model):
    AGENCY_CHOICES = [
        ('DGMS_DIRECTORATE', 'Directorate General of Mines Safety (DGMS)'),
        ('CPCB_POLLUTION_BOARD', 'Central Pollution Control Board (CPCB)'),
        ('INTERNAL_STATUTORY_COMMITTEE', 'Joint Safety Committee / Internal Audit'),
        ('THIRD_PARTY_SAFETY_AUDIT', 'Accredited Third-Party Mining Safety Council'),
    ]

    GRADE_CHOICES = [
        ('GRADE_A_EXCELLENT', 'Grade A - Exemplary Statutory Compliance (>=90%)'),
        ('GRADE_B_COMPLIANT', 'Grade B - Substantially Compliant (75-89%)'),
        ('GRADE_C_PROVISIONAL_REMEDIAL', 'Grade C - Provisional Compliance / Remediations Required (60-74%)'),
        ('GRADE_D_STOP_WORK_RECOMMENDED', 'Grade D - Critical Non-Compliance / Stop-Work Recommended (<60%)'),
    ]

    STATUS_CHOICES = [
        ('SCHEDULED', 'Audit Scheduled'),
        ('IN_INSPECTION', 'Physical Audit In Progress'),
        ('REPORT_DRAFTED', 'Draft Report Under Review'),
        ('OFFICIALLY_CERTIFIED', 'Officially Certified by Statutory Inspector'),
        ('APPEALED', 'Notice Appealed by Mine Operator'),
    ]

    audit_id = models.CharField(max_length=50, unique=True)
    mine = models.ForeignKey(MineSite, on_delete=models.CASCADE, related_name='statutory_audits')
    auditing_agency = models.CharField(max_length=35, choices=AGENCY_CHOICES, default='DGMS_DIRECTORATE')
    lead_auditor_name = models.CharField(max_length=120)
    auditor_designation = models.CharField(max_length=120, default='Deputy Director of Mines Safety')
    scheduled_date = models.DateField()
    conducted_date = models.DateField(null=True, blank=True)
    safety_compliance_score = models.FloatField(default=85.0)
    environmental_compliance_score = models.FloatField(default=82.0)
    overall_governance_score = models.FloatField(default=83.5)
    grade_rating = models.CharField(max_length=35, choices=GRADE_CHOICES, default='GRADE_B_COMPLIANT')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='SCHEDULED')
    executive_summary = models.TextField(blank=True)
    statutory_directives = models.TextField(blank=True)
    report_pdf = models.FileField(upload_to='reports/', blank=True, null=True)

    class Meta:
        ordering = ['-scheduled_date']

    def __str__(self):
        return f"[{self.audit_id}] {self.mine.name} - Score: {self.overall_governance_score:.1f}% ({self.get_grade_rating_display()})"


class EmergencyIncident(models.Model):
    TYPE_CHOICES = [
        ('METHANE_SURGE_EXPLOSION_RISK', 'Sudden Methane (CH4) Surge & Flammable Pocket Inflow'),
        ('STRATA_ROOF_COLLAPSE', 'Geotechnical Strata Instability & Impending Roof Fall'),
        ('SPONTANEOUS_FIRE_COAL_SEAM', 'Spontaneous Heating & Subsurface Coal Seam Fire'),
        ('WATER_INUNDATION_SURGE', 'Old Workings Inundation & Hazardous Water Inflow'),
        ('BLASTING_PERIMETER_BREACH', 'Unauthorized Personnel Intrusion in Blasting Radial Zone'),
        ('TOXIC_GAS_ASPHYXIATION', 'Carbon Monoxide (CO) Spike & Oxygen Deficit Crisis'),
    ]

    SEVERITY_CHOICES = [
        ('LEVEL_1_WARNING', 'Level 1: Localized Advisory Warning'),
        ('LEVEL_2_HIGH_ALERT', 'Level 2: High Alert - Halt Activity in Section'),
        ('LEVEL_3_CRITICAL_EVACUATION', 'Level 3: Critical Danger - Immediate Whole-Pit Evacuation'),
    ]

    STATUS_CHOICES = [
        ('ACTIVE_EMERGENCY', 'Active Emergency Incident in Progress'),
        ('EVACUATION_IN_PROGRESS', 'Worker Evacuation & Muster Count Underway'),
        ('CONTAINED', 'Hazard Contained by Rescue & Ventilation Squad'),
        ('ALL_CLEAR_RESOLVED', 'All Clear Certified - Safe for Re-entry'),
    ]

    incident_code = models.CharField(max_length=50, unique=True)
    mine = models.ForeignKey(MineSite, on_delete=models.CASCADE, related_name='emergency_incidents')
    pit_zone = models.ForeignKey(PitZone, on_delete=models.CASCADE, related_name='emergency_incidents')
    incident_type = models.CharField(max_length=35, choices=TYPE_CHOICES)
    severity = models.CharField(max_length=30, choices=SEVERITY_CHOICES, default='LEVEL_2_HIGH_ALERT')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='ACTIVE_EMERGENCY')
    triggered_at = models.DateTimeField(default=timezone.now)
    resolved_at = models.DateTimeField(null=True, blank=True)

    estimated_workers_in_zone = models.IntegerField(default=18)
    evacuated_workers_count = models.IntegerField(default=0)
    casualty_injuries = models.IntegerField(default=0)
    casualty_fatalities = models.IntegerField(default=0) # Mandatory statutory DGMS Form IV field

    alarm_siren_triggered = models.BooleanField(default=True)
    ventilation_boost_engaged = models.BooleanField(default=True)
    dgms_notification_dispatched = models.BooleanField(default=True)
    incident_log = models.TextField(blank=True)

    class Meta:
        ordering = ['-triggered_at']

    def __str__(self):
        return f"[{self.incident_code}] {self.get_incident_type_display()} - {self.get_status_display()}"


class Worker(models.Model):
    DESIGNATION_CHOICES = [
        ('MINING_SIRDAR', 'Mining Sirdar (Competent Safety Supervisor)'),
        ('OVERMAN', 'Overman (Statutory Shift In-Charge)'),
        ('COAL_CUTTER', 'Continuous Miner & Coal Cutting Machine Operator'),
        ('LOADER', 'Underground Loader / Shuttle Car Driver'),
        ('SHOT_FIRER_BLASTER', 'Certified Shot-Firer / Blaster'),
        ('VENTILATION_MAN', 'Ventilation & Brattice Specialist'),
        ('ELECTRICAL_SUPERVISOR', 'Statutory Electrical Supervisor (FLAMEPROOF Equip)'),
        ('MINE_SURVEYOR', 'Colliery Surveyor'),
        ('HAULAGE_OPERATOR', 'Haulage Winch & Conveyor Operator'),
    ]

    PME_CHOICES = [
        ('FIT_FOR_DUTY', 'Medically Fit (Valid DGMS PME Certificate)'),
        ('OVERDUE_FOR_EXAM', 'Overdue for Statutory 5-Year PME Examination'),
        ('PNEUMOCONIOSIS_SUSPECT', 'Medical Observation: Early Dust Pneumoconiosis Marker'),
        ('TEMPORARY_MEDICAL_HOLD', 'Temporary Restriction: Audiometry / Respiratory Hold'),
    ]

    employee_id = models.CharField(max_length=50, unique=True)
    full_name = models.CharField(max_length=120)
    mine = models.ForeignKey(MineSite, on_delete=models.CASCADE, related_name='workers')
    assigned_zone = models.ForeignKey(PitZone, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_workers')
    designation = models.CharField(max_length=30, choices=DESIGNATION_CHOICES, default='COAL_CUTTER')
    contact_phone = models.CharField(max_length=20)
    emergency_contact = models.CharField(max_length=20)
    blood_group = models.CharField(max_length=10, default='O+')

    # Statutory Certifications (Mines Act 1952 / CMR 2017)
    vtc_certificate_valid_till = models.DateField(help_text="Vocational Training Centre (VTC) Safety Refresher Expiry")
    pme_last_conducted = models.DateField(help_text="Last Periodic Medical Examination (PME)")
    pme_status = models.CharField(max_length=30, choices=PME_CHOICES, default='FIT_FOR_DUTY')

    # Live Underground Tracking
    is_underground_now = models.BooleanField(default=False)
    last_biometric_scan = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['full_name']

    def __str__(self):
        return f"{self.full_name} ({self.employee_id}) - {self.get_designation_display()}"


class ESGEnvironmentalLog(models.Model):
    mine = models.ForeignKey(MineSite, on_delete=models.CASCADE, related_name='esg_logs')
    report_period = models.CharField(max_length=50, help_text="e.g., Nov 2026 or 2026-Q3")
    recorded_date = models.DateField(default=timezone.now)

    total_coal_mined_tonnes = models.FloatField(default=75000.0)
    diesel_consumed_kiloliters = models.FloatField(default=120.0)
    power_grid_mwh = models.FloatField(default=1450.0)
    renewable_solar_mwh = models.FloatField(default=320.0)
    carbon_ghg_emissions_mt = models.FloatField(default=2850.0)

    # Water & Effluent Management (CPCB Standards)
    water_discharged_megaliters = models.FloatField(default=14.2)
    water_treated_pct = models.FloatField(default=96.5)
    discharge_water_ph = models.FloatField(default=7.4, help_text="Permissible CPCB range: 6.5 - 8.5")
    water_total_suspended_solids_mg_l = models.FloatField(default=48.0, help_text="CPCB Limit: < 100 mg/L")

    # Air Quality & Ecological Reclamation
    ambient_pm10_average = models.FloatField(default=82.0, help_text="CPCB 24h standard: 100 ug/m3")
    ambient_pm25_average = models.FloatField(default=42.0, help_text="CPCB 24h standard: 60 ug/m3")
    plantation_saplings_target = models.IntegerField(default=5000)
    plantation_saplings_planted = models.IntegerField(default=5600)
    overburden_reclaimed_hectares = models.FloatField(default=18.5)
    reclamation_compliance_pct = models.FloatField(default=92.0)

    class Meta:
        ordering = ['-recorded_date']

    def __str__(self):
        return f"{self.mine.code} ESG - {self.report_period}"
