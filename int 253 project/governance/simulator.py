import random
import uuid
from datetime import datetime, timedelta
from django.utils import timezone
from django.contrib.auth.models import User
from governance.models import (
    UserProfile, MineSite, PitZone, ComplianceRegulation,
    IoTTelemetry, ComplianceViolation, AIVisionInspection,
    StatutoryAudit, EmergencyIncident, Worker, ESGEnvironmentalLog
)
from governance.ai_engine import CoalMineHazardAI

class MineTelemetrySimulator:
    """
    Real-time IoT Telemetry Stream Generator and Scenario Injector for Coal Mines.
    """

    @classmethod
    def generate_reading_for_zone(cls, zone, scenario='NORMAL'):
        """
        Generates a realistic telemetry data point for a pit zone based on scenario,
        evaluates with AI, creates database record, and auto-generates statutory violations if thresholds breached.
        """
        ai = CoalMineHazardAI()

        if scenario == 'NORMAL':
            ch4 = round(random.uniform(0.10, 0.45), 2)
            co = round(random.uniform(4.0, 14.0), 1)
            o2 = round(random.uniform(20.4, 20.9), 1)
            co2 = round(random.uniform(0.03, 0.08), 2)
            air_vel = round(random.uniform(1.2, 1.8), 2)
            temp = round(random.uniform(25.0, 29.0), 1)
            humidity = round(random.uniform(60.0, 78.0), 1)
            dust_pm25 = round(random.uniform(25.0, 48.0), 1)
            dust_pm10 = round(random.uniform(50.0, 85.0), 1)
            noise = round(random.uniform(68.0, 78.0), 1)
            vibration = round(random.uniform(0.3, 1.1), 2)
            roof_pressure = round(random.uniform(165.0, 195.0), 1)

        elif scenario == 'METHANE_SURGE':
            # Critical methane gas inflow breach
            ch4 = round(random.uniform(1.28, 1.75), 2)
            co = round(random.uniform(28.0, 45.0), 1)
            o2 = round(random.uniform(18.5, 19.3), 1)
            co2 = round(random.uniform(0.12, 0.25), 2)
            air_vel = round(random.uniform(0.35, 0.60), 2)
            temp = round(random.uniform(32.0, 36.5), 1)
            humidity = round(random.uniform(80.0, 92.0), 1)
            dust_pm25 = round(random.uniform(70.0, 120.0), 1)
            dust_pm10 = round(random.uniform(160.0, 240.0), 1)
            noise = round(random.uniform(82.0, 89.0), 1)
            vibration = round(random.uniform(1.5, 3.2), 2)
            roof_pressure = round(random.uniform(210.0, 245.0), 1)

        elif scenario == 'VENTILATION_FAILURE':
            # Ventilation shaft stoppage / brattice collapse
            ch4 = round(random.uniform(0.85, 1.20), 2)
            co = round(random.uniform(32.0, 48.0), 1)
            o2 = round(random.uniform(18.1, 18.9), 1)
            co2 = round(random.uniform(0.20, 0.40), 2)
            air_vel = round(random.uniform(0.08, 0.25), 2)
            temp = round(random.uniform(36.0, 42.0), 1)
            humidity = round(random.uniform(88.0, 96.0), 1)
            dust_pm25 = round(random.uniform(110.0, 180.0), 1)
            dust_pm10 = round(random.uniform(220.0, 340.0), 1)
            noise = round(random.uniform(62.0, 70.0), 1)
            vibration = round(random.uniform(0.8, 1.6), 2)
            roof_pressure = round(random.uniform(190.0, 220.0), 1)

        elif scenario == 'STRATA_ROOF_COLLAPSE':
            # Micro-seismic burst / roof weighting event
            ch4 = round(random.uniform(0.40, 0.70), 2)
            co = round(random.uniform(15.0, 26.0), 1)
            o2 = round(random.uniform(19.8, 20.4), 1)
            co2 = round(random.uniform(0.05, 0.10), 2)
            air_vel = round(random.uniform(0.8, 1.4), 2)
            temp = round(random.uniform(28.0, 31.0), 1)
            humidity = round(random.uniform(65.0, 80.0), 1)
            dust_pm25 = round(random.uniform(140.0, 260.0), 1)
            dust_pm10 = round(random.uniform(290.0, 480.0), 1)
            noise = round(random.uniform(92.0, 108.0), 1)
            vibration = round(random.uniform(6.8, 11.5), 2) # Highly dangerous
            roof_pressure = round(random.uniform(310.0, 385.0), 1)

        elif scenario == 'SPONTANEOUS_FIRE':
            # Subterranean spontaneous coal heating in old goaf
            ch4 = round(random.uniform(0.60, 0.95), 2)
            co = round(random.uniform(55.0, 95.0), 1) # Severe CO spike
            o2 = round(random.uniform(18.2, 19.1), 1)
            co2 = round(random.uniform(0.35, 0.65), 2)
            air_vel = round(random.uniform(0.6, 1.1), 2)
            temp = round(random.uniform(38.0, 46.5), 1)
            humidity = round(random.uniform(75.0, 90.0), 1)
            dust_pm25 = round(random.uniform(85.0, 140.0), 1)
            dust_pm10 = round(random.uniform(180.0, 260.0), 1)
            noise = round(random.uniform(74.0, 82.0), 1)
            vibration = round(random.uniform(1.2, 2.4), 2)
            roof_pressure = round(random.uniform(205.0, 240.0), 1)

        # Execute AI diagnostic evaluation
        ai_res = ai.analyze_telemetry(
            ch4=ch4, co=co, o2=o2, velocity=air_vel,
            temp=temp, dust_pm10=dust_pm10, vibration=vibration,
            roof_pressure=roof_pressure, co2=co2
        )

        # Create IoT telemetry record
        telemetry = IoTTelemetry.objects.create(
            pit_zone=zone,
            timestamp=timezone.now(),
            methane_ch4=ch4,
            carbon_monoxide_co=co,
            oxygen_o2=o2,
            carbon_dioxide_co2=co2,
            air_velocity_mps=air_vel,
            ambient_temp_c=temp,
            relative_humidity_pct=humidity,
            dust_pm25=dust_pm25,
            dust_pm10=dust_pm10,
            noise_db=noise,
            strata_vibration_mms=vibration,
            hydraulic_roof_pressure_bar=roof_pressure,
            ai_hazard_score=ai_res['ai_hazard_score'],
            ai_hazard_level=ai_res['ai_hazard_level'],
            methane_explosion_risk_pct=ai_res['methane_explosion_risk_pct'],
            grahams_ratio=ai_res['grahams_ratio'],
            is_anomaly=ai_res['is_anomaly'],
            anomaly_reasons=" | ".join(ai_res['anomalies'])
        )

        # Update Zone Safety Status
        zone.last_hazard_index = ai_res['ai_hazard_score']
        zone.last_telemetry_update = timezone.now()

        if ai_res['ai_hazard_level'] == 'CRITICAL_EVACUATION':
            zone.current_safety_status = 'CRITICAL_EVACUATE'
            cls._trigger_auto_incident(zone, scenario, ai_res)
        elif ai_res['ai_hazard_level'] == 'HIGH_RISK':
            zone.current_safety_status = 'WARNING_ALERT'
            cls._trigger_auto_violation(zone, ai_res)
        elif ai_res['ai_hazard_level'] == 'ELEVATED':
            zone.current_safety_status = 'ADVISORY'
        else:
            zone.current_safety_status = 'NORMAL'

        zone.save()
        return telemetry

    @classmethod
    def _trigger_auto_violation(cls, zone, ai_res):
        """Auto-creates compliance violation ticket for high-risk sensor anomalies"""
        reg = ComplianceRegulation.objects.filter(reg_code__icontains='CMR-2017').first()
        if not reg:
            reg = ComplianceRegulation.objects.first()

        violation_id = f"VIO-AI-{uuid.uuid4().hex[:6].upper()}"

        title = f"AI IoT Alert: Elevated Hazard ({ai_res['ai_hazard_score']}%) in {zone.name}"
        desc = "Continuous AI telemetry stream detected statutory threshold anomalies:\n" + "\n".join(ai_res['anomalies'])

        ComplianceViolation.objects.create(
            violation_id=violation_id,
            mine=zone.mine,
            pit_zone=zone,
            regulation=reg,
            title=title,
            description=desc,
            severity='HIGH',
            detected_source='AI_SENSOR_STREAM',
            status='DETECTED',
            fine_imposed=50000.00
        )

    @classmethod
    def _trigger_auto_incident(cls, zone, scenario, ai_res):
        """Auto-triggers emergency alert when critical hazard threshold breached"""
        type_map = {
            'METHANE_SURGE': 'METHANE_SURGE_EXPLOSION_RISK',
            'STRATA_ROOF_COLLAPSE': 'STRATA_ROOF_COLLAPSE',
            'SPONTANEOUS_FIRE': 'SPONTANEOUS_FIRE_COAL_SEAM',
            'VENTILATION_FAILURE': 'TOXIC_GAS_ASPHYXIATION',
        }
        inc_type = type_map.get(scenario, 'METHANE_SURGE_EXPLOSION_RISK')
        inc_code = f"INC-CRIT-{uuid.uuid4().hex[:6].upper()}"

        # Check if an active emergency already exists for this zone
        existing = EmergencyIncident.objects.filter(pit_zone=zone, status='ACTIVE_EMERGENCY').first()
        if not existing:
            EmergencyIncident.objects.create(
                incident_code=inc_code,
                mine=zone.mine,
                pit_zone=zone,
                incident_type=inc_type,
                severity='LEVEL_3_CRITICAL_EVACUATION',
                status='ACTIVE_EMERGENCY',
                estimated_workers_in_zone=zone.assigned_workers.filter(is_underground_now=True).count() or 14,
                alarm_siren_triggered=True,
                ventilation_boost_engaged=True,
                dgms_notification_dispatched=True,
                incident_log=f"Autonomous AI Emergency trigger at {timezone.now().strftime('%Y-%m-%d %H:%M:%S')}.\nAI Hazard Score: {ai_res['ai_hazard_score']}%.\nViolations: {'; '.join(ai_res['anomalies'])}"
            )


def seed_database():
    """
    Seeds comprehensive realistic demo data for the Coal Mine Governance System.
    """
    # 1. Create Default Users & Profiles
    admin_user, _ = User.objects.get_or_create(
        username='admin',
        defaults={'email': 'admin@coalmine-governance.gov.in', 'first_name': 'DGMS Chief', 'last_name': 'Director', 'is_staff': True, 'is_superuser': True}
    )
    admin_user.set_password('admin123')
    admin_user.save()

    UserProfile.objects.get_or_create(
        user=admin_user,
        defaults={'role': 'DGMS_INSPECTOR', 'badge_number': 'DGMS-HQ-001', 'department': 'Directorate General of Mines Safety, Dhanbad'}
    )

    safety_user, _ = User.objects.get_or_create(
        username='safety_officer',
        defaults={'email': 'safety@jhariacoal.com', 'first_name': 'Rajesh', 'last_name': 'Sharma', 'is_staff': True}
    )
    safety_user.set_password('safety123')
    safety_user.save()

    UserProfile.objects.get_or_create(
        user=safety_user,
        defaults={'role': 'SAFETY_OFFICER', 'badge_number': 'SO-BCCL-442', 'department': 'Safety & Strata Control Division'}
    )

    # 2. Create Mine Sites
    mine1, _ = MineSite.objects.get_or_create(
        code='BCCL-JHR-04',
        defaults={
            'name': 'Jharia Underground Colliery Block-IV',
            'subsidiary': 'Bharat Coking Coal Limited (BCCL)',
            'location': 'Dhanbad District',
            'state': 'Jharkhand',
            'mine_type': 'UNDERGROUND',
            'statutory_license_number': 'DGMS/CZ/DHN/CL-2018/89',
            'dgms_zone': 'Central Zone - Dhanbad Directorate',
            'total_area_hectares': 520.0,
            'approved_depth_meters': 420,
            'annual_target_tonnes': 1400000.0,
            'actual_production_tonnes': 1180000.0,
            'status': 'ACTIVE'
        }
    )

    mine2, _ = MineSite.objects.get_or_create(
        code='SECL-KRB-09',
        defaults={
            'name': 'Korba West Mega Opencast Project',
            'subsidiary': 'South Eastern Coalfields Limited (SECL)',
            'location': 'Korba Mining Belt',
            'state': 'Chhattisgarh',
            'mine_type': 'OPENCAST',
            'statutory_license_number': 'DGMS/WZ/BIL/OP-2019/142',
            'dgms_zone': 'Western Zone - Bilaspur',
            'total_area_hectares': 1450.0,
            'approved_depth_meters': 180,
            'annual_target_tonnes': 8500000.0,
            'actual_production_tonnes': 7920000.0,
            'status': 'ACTIVE'
        }
    )

    mine3, _ = MineSite.objects.get_or_create(
        code='NCL-SNG-02',
        defaults={
            'name': 'Singrauli Super Coal Complex',
            'subsidiary': 'Northern Coalfields Limited (NCL)',
            'location': 'Singrauli Energy Hub',
            'state': 'Madhya Pradesh',
            'mine_type': 'MIXED',
            'statutory_license_number': 'DGMS/NZ/JBP/MX-2021/304',
            'dgms_zone': 'Northern Zone - Jabalpur',
            'total_area_hectares': 980.0,
            'approved_depth_meters': 260,
            'annual_target_tonnes': 3500000.0,
            'actual_production_tonnes': 3100000.0,
            'status': 'ACTIVE'
        }
    )

    # 3. Create Pit Zones for Mine 1 (Jharia Underground)
    zones_data = [
        ('Shaft No. 3 - Seam XI Deep Face', 'Z-UG-01', 'UNDERGROUND_SEAM', 380.0, 45, 1450, True, 'NORMAL', 14.2),
        ('Incline No. 2 - Longwall Face South', 'Z-UG-02', 'UNDERGROUND_SEAM', 290.0, 50, 1500, True, 'WARNING_ALERT', 68.5),
        ('North District Main Ventilation Return', 'Z-UG-03', 'VENTILATION_DISTRICT', 340.0, 15, 1850, True, 'NORMAL', 22.0),
        ('Main Skip Shaft & Man-Riding Station', 'Z-UG-04', 'MAIN_SHAFT', 410.0, 60, 1200, True, 'NORMAL', 8.5),
        ('Surface Coal Handling & Silo Plant', 'Z-SUR-01', 'COAL_PREPARATION_PLANT', 0.0, 35, 900, True, 'NORMAL', 12.0),
    ]

    created_zones = []
    for name, code, ztype, depth, cap, fan_rpm, spr, status, haz in zones_data:
        z, _ = PitZone.objects.get_or_create(
            mine=mine1, zone_code=code,
            defaults={
                'name': name,
                'zone_category': ztype,
                'depth_meters': depth,
                'max_worker_capacity': cap,
                'ventilation_fan_rpm': fan_rpm,
                'water_sprinklers_active': spr,
                'current_safety_status': status,
                'last_hazard_index': haz
            }
        )
        created_zones.append(z)

    # Zones for Mine 2 (Korba Opencast)
    PitZone.objects.get_or_create(
        mine=mine2, zone_code='Z-OC-01',
        defaults={
            'name': 'Pit-A Heavy Haul Road Corridor',
            'zone_category': 'HAUL_ROAD',
            'depth_meters': 80.0,
            'max_worker_capacity': 40,
            'current_safety_status': 'NORMAL',
            'last_hazard_index': 18.0
        }
    )
    PitZone.objects.get_or_create(
        mine=mine2, zone_code='Z-OC-02',
        defaults={
            'name': 'Overburden Dump East Ridge 04',
            'zone_category': 'OVERBURDEN_DUMP',
            'depth_meters': 30.0,
            'max_worker_capacity': 25,
            'current_safety_status': 'NORMAL',
            'last_hazard_index': 24.5
        }
    )
    PitZone.objects.get_or_create(
        mine=mine2, zone_code='Z-OC-03',
        defaults={
            'name': 'Bench 6 Heavy Blasting Radial Sector',
            'zone_category': 'BLASTING_ZONE',
            'depth_meters': 120.0,
            'max_worker_capacity': 10,
            'current_safety_status': 'ADVISORY',
            'last_hazard_index': 42.0
        }
    )

    # 4. Create Statutory Compliance Regulations (DGMS CMR 2017 / CPCB)
    regs_data = [
        ('CMR-2017-R160', 'Methane (CH4) Permissible Concentration & Electric Cut-off', 'DGMS', 'VENTILATION_GAS',
         'Mandates that inflammable gas concentration shall not exceed 0.75% in the general body of return air or 1.25% at any place underground. Immediate power isolation mandated if 1.25% is exceeded.',
         'CH4 <= 0.75% working face, CH4 <= 1.25% absolute maximum', 100000.0, True),

        ('CMR-2017-R153', 'Statutory Minimum Airflow & Ventilation Standards', 'DGMS', 'VENTILATION_GAS',
         'Mandates continuous mechanical ventilation delivering not less than 6 cubic meters per minute per person underground and air velocity not less than 0.5 m/s at the coal face.',
         'Air Velocity >= 0.5 m/s, O2 >= 19.5%', 75000.0, False),

        ('CMR-2017-R142', 'Systematic Support Plan (Strata Control & Roof Support)', 'DGMS', 'ROOF_SUPPORT',
         'Requires strict adherence to the Systematic Support Rules (SSR) using certified hydraulic props, resin roof bolts, and continuous micro-seismic load cell monitoring.',
         'Support Load >= 150 bar, Vibration PPV <= 5.0 mm/s', 85000.0, True),

        ('CMR-2017-R138', 'Spontaneous Heating & Mine Fire Precautionary Controls', 'DGMS', 'MINE_SAFETY',
         'Mandates continuous monitoring of Carbon Monoxide (CO) and Graham\'s Ratio in sealed off goaves and return airways to detect subterranean spontaneous combustion.',
         'CO <= 25 ppm, Graham\'s Ratio < 0.4', 90000.0, True),

        ('CMR-2017-R194', 'Mandatory Personal Protective Equipment (PPE) Compliance', 'DGMS', 'WORKER_HEALTH',
         'Every person entering mine workings must wear DGMS approved safety helmet, high-visibility vest, steel-toed boots, and dust filtration mask.',
         '100% PPE compliance for all underground personnel', 25000.0, False),

        ('CPCB-ENV-AIR-04', 'Respirable Particulate Matter (PM10 & PM2.5) Industrial Norms', 'CPCB', 'ENVIRONMENT_AIR_WATER',
         'Air (Prevention and Control of Pollution) Act standards for mining areas: 24-hour average PM10 shall not exceed 100 ug/m3 and continuous mist suppression on haul roads.',
         'PM10 <= 100 ug/m3, PM2.5 <= 60 ug/m3', 150000.0, False),

        ('CPCB-ENV-WAT-09', 'Mine Drainage & Effluent Treatment Discharge Standard', 'CPCB', 'ENVIRONMENT_AIR_WATER',
         'Discharged treated mine effluent must maintain pH between 6.5 and 8.5 and Total Suspended Solids (TSS) under 100 mg/L before surface water discharge.',
         'pH: 6.5 - 8.5, TSS <= 100 mg/L', 120000.0, False),

        ('MINES-ACT-1952-S22', 'DGMS Statutory Stop-Work Order for Imminent Danger', 'MINES_ACT_1952', 'MINE_SAFETY',
         'Section 22 powers allowing statutory inspectors to prohibit employment in any mine section where imminent safety or health danger exists.',
         'Zero tolerance for unmitigated critical safety violations', 250000.0, True),
    ]

    created_regs = {}
    for code, title, auth, area, desc, limits, fine, stop_work in regs_data:
        r, _ = ComplianceRegulation.objects.get_or_create(
            reg_code=code,
            defaults={
                'title': title,
                'statutory_body': auth,
                'compliance_area': area,
                'standard_description': desc,
                'threshold_limits_text': limits,
                'statutory_penalty_amount': fine,
                'stop_work_mandate': stop_work
            }
        )
        created_regs[code] = r

    # 5. Create Sample Workers
    worker_names = [
        ("Sanjay Kumar Mahto", "EMP-BCCL-1001", "MINING_SIRDAR", "B+", created_zones[0], True, "FIT_FOR_DUTY"),
        ("Bikash Ranjan Das", "EMP-BCCL-1002", "OVERMAN", "O+", created_zones[1], True, "FIT_FOR_DUTY"),
        ("Manoj Soren", "EMP-BCCL-1003", "COAL_CUTTER", "A+", created_zones[0], True, "FIT_FOR_DUTY"),
        ("Amitabh Kujur", "EMP-BCCL-1004", "SHOT_FIRER_BLASTER", "B-", created_zones[1], True, "FIT_FOR_DUTY"),
        ("Dilip Tudu", "EMP-BCCL-1005", "VENTILATION_MAN", "O-", created_zones[2], True, "FIT_FOR_DUTY"),
        ("Prakash Karmakar", "EMP-BCCL-1006", "ELECTRICAL_SUPERVISOR", "AB+", created_zones[3], True, "FIT_FOR_DUTY"),
        ("Rameshwar Yadav", "EMP-BCCL-1007", "LOADER", "O+", created_zones[0], True, "OVERDUE_FOR_EXAM"),
        ("Sunil Murmu", "EMP-BCCL-1008", "HAULAGE_OPERATOR", "B+", created_zones[3], False, "FIT_FOR_DUTY"),
        ("Arjun Hembram", "EMP-BCCL-1009", "COAL_CUTTER", "A-", created_zones[1], True, "TEMPORARY_MEDICAL_HOLD"),
        ("Deepak Mahato", "EMP-BCCL-1010", "MINE_SURVEYOR", "O+", created_zones[0], False, "FIT_FOR_DUTY"),
    ]

    for name, eid, desig, blood, zone, ug, pme in worker_names:
        Worker.objects.get_or_create(
            employee_id=eid,
            defaults={
                'full_name': name,
                'mine': mine1,
                'assigned_zone': zone,
                'designation': desig,
                'contact_phone': '+91-98351' + str(random.randint(10000, 99999)),
                'emergency_contact': '+91-94311' + str(random.randint(10000, 99999)),
                'blood_group': blood,
                'vtc_certificate_valid_till': (timezone.now() + timedelta(days=random.randint(45, 360))).date(),
                'pme_last_conducted': (timezone.now() - timedelta(days=random.randint(180, 1600))).date(),
                'pme_status': pme,
                'is_underground_now': ug,
                'last_biometric_scan': timezone.now() - timedelta(minutes=random.randint(10, 240)) if ug else None
            }
        )

    # 6. Generate 24-Hour Historical Telemetry Logs for Charts
    base_time = timezone.now() - timedelta(hours=12)
    ai = CoalMineHazardAI()

    for zone in created_zones[:3]:
        for step in range(24):
            t_time = base_time + timedelta(minutes=step * 30)

            # Let zone 1 experience an elevated event at step 18
            if zone == created_zones[1] and 16 <= step <= 20:
                ch4 = round(0.72 + (step - 16) * 0.12, 2)
                co = round(26.0 + (step - 16) * 5.0, 1)
                o2 = round(19.8 - (step - 16) * 0.2, 1)
                air_vel = round(max(0.4, 1.2 - (step - 16) * 0.15), 2)
            else:
                ch4 = round(random.uniform(0.12, 0.38), 2)
                co = round(random.uniform(5.0, 12.0), 1)
                o2 = round(random.uniform(20.4, 20.8), 1)
                air_vel = round(random.uniform(1.1, 1.6), 2)

            temp = round(random.uniform(26.0, 29.5), 1)
            pm10 = round(random.uniform(55.0, 85.0), 1)
            vib = round(random.uniform(0.4, 1.2), 2)
            roof = round(random.uniform(170.0, 195.0), 1)

            res = ai.analyze_telemetry(ch4, co, o2, air_vel, temp, pm10, vib, roof)

            IoTTelemetry.objects.create(
                pit_zone=zone,
                timestamp=t_time,
                methane_ch4=ch4,
                carbon_monoxide_co=co,
                oxygen_o2=o2,
                carbon_dioxide_co2=0.04,
                air_velocity_mps=air_vel,
                ambient_temp_c=temp,
                relative_humidity_pct=68.0,
                dust_pm25=pm10 * 0.45,
                dust_pm10=pm10,
                noise_db=74.0,
                strata_vibration_mms=vib,
                hydraulic_roof_pressure_bar=roof,
                ai_hazard_score=res['ai_hazard_score'],
                ai_hazard_level=res['ai_hazard_level'],
                methane_explosion_risk_pct=res['methane_explosion_risk_pct'],
                grahams_ratio=res['grahams_ratio'],
                is_anomaly=res['is_anomaly'],
                anomaly_reasons=" | ".join(res['anomalies'])
            )

    # 7. Create Compliance Violations
    ComplianceViolation.objects.get_or_create(
        violation_id='VIO-2026-0041',
        defaults={
            'mine': mine1,
            'pit_zone': created_zones[1],
            'regulation': created_regs['CMR-2017-R160'],
            'title': 'Elevated Methane Inflow (0.84%) at Working Longwall Face',
            'description': 'Continuous gas monitoring detected methane accumulating above 0.75% during shearer cutting. Auxiliary ventilation duct leakage noted.',
            'severity': 'HIGH',
            'detected_source': 'AI_SENSOR_STREAM',
            'status': 'CAPA_ASSIGNED',
            'reported_at': timezone.now() - timedelta(hours=6),
            'assigned_to': safety_user,
            'fine_imposed': 50000.0,
            'corrective_action_plan': '1. Replaced torn brattice cloth.\n2. Increased auxiliary booster fan capacity to 18 m3/min.\n3. Continuous methane probe calibrated.'
        }
    )

    ComplianceViolation.objects.get_or_create(
        violation_id='VIO-2026-0038',
        defaults={
            'mine': mine1,
            'pit_zone': created_zones[0],
            'regulation': created_regs['CMR-2017-R194'],
            'title': 'Worker Missing Mandatory High-Vis Safety Vest in Shaft Incline',
            'description': 'AI Vision Camera detected loader operator without fluorescent reflective jacket in dark haulage incline.',
            'severity': 'MEDIUM',
            'detected_source': 'AI_VISION_INSPECTOR',
            'status': 'REMEDIATION_SUBMITTED',
            'reported_at': timezone.now() - timedelta(days=1),
            'assigned_to': safety_user,
            'fine_imposed': 10000.0,
            'corrective_action_plan': 'Reflective vests issued from lamp room store; shift sirdar conducted safety briefing.'
        }
    )

    ComplianceViolation.objects.get_or_create(
        violation_id='VIO-2026-0022',
        defaults={
            'mine': mine2,
            'pit_zone': None,
            'regulation': created_regs['CPCB-ENV-AIR-04'],
            'title': 'Fugitive Dust PM10 Exceedance (142 ug/m3) on Haul Road',
            'description': 'Water misting tanker frequency lapsed during peak coal dumper dispatch hours, exceeding 24h CPCB standards.',
            'severity': 'MEDIUM',
            'detected_source': 'DGMS_STATUTORY_AUDIT',
            'status': 'VERIFIED_CLOSED',
            'reported_at': timezone.now() - timedelta(days=5),
            'assigned_to': safety_user,
            'fine_imposed': 75000.0,
            'corrective_action_plan': 'Automated misting cannons installed at 200m intervals along main dispatch haul road.',
            'closed_at': timezone.now() - timedelta(days=2),
            'closed_by': admin_user
        }
    )

    # 8. Create Statutory Audits
    StatutoryAudit.objects.get_or_create(
        audit_id='DGMS-AUD-2026-Q3-01',
        defaults={
            'mine': mine1,
            'auditing_agency': 'DGMS_DIRECTORATE',
            'lead_auditor_name': 'Dr. S. K. Mukherjee',
            'auditor_designation': 'Deputy Director of Mines Safety (Eastern Zone)',
            'scheduled_date': timezone.now().date() - timedelta(days=15),
            'conducted_date': timezone.now().date() - timedelta(days=12),
            'safety_compliance_score': 88.5,
            'environmental_compliance_score': 84.0,
            'overall_governance_score': 86.8,
            'grade_rating': 'GRADE_B_COMPLIANT',
            'status': 'OFFICIALLY_CERTIFIED',
            'executive_summary': 'Comprehensive inspection of underground ventilation districts, strata support, and flameproof electrical switchgear. Overall operations comply with Coal Mines Regulations 2017.',
            'statutory_directives': 'Ensure zero backlog of 5-year Periodic Medical Examinations (PME) for coal-face drillers within 45 days.'
        }
    )

    # 9. Create ESG Environmental Record
    ESGEnvironmentalLog.objects.get_or_create(
        mine=mine1,
        report_period='November 2026',
        defaults={
            'recorded_date': timezone.now().date(),
            'total_coal_mined_tonnes': 98500.0,
            'diesel_consumed_kiloliters': 145.0,
            'power_grid_mwh': 1620.0,
            'renewable_solar_mwh': 380.0,
            'carbon_ghg_emissions_mt': 3120.0,
            'water_discharged_megaliters': 18.4,
            'water_treated_pct': 97.2,
            'discharge_water_ph': 7.3,
            'water_total_suspended_solids_mg_l': 42.0,
            'ambient_pm10_average': 78.5,
            'ambient_pm25_average': 38.0,
            'plantation_saplings_target': 6000,
            'plantation_saplings_planted': 6450,
            'overburden_reclaimed_hectares': 22.0,
            'reclamation_compliance_pct': 94.5
        }
    )

    return True
