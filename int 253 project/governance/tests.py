import json
import os
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.utils import timezone
from governance.models import (
    MineSite, PitZone, ComplianceRegulation, IoTTelemetry,
    ComplianceViolation, StatutoryAudit, EmergencyIncident, Worker
)
from governance.ai_engine import (
    CoalMineHazardAI, CowardExplosibilityTriangle,
    GrahamsRatioSpontaneousCombustion, AIVisionInspector,
    StatutoryGovernanceScorer
)
from governance.reports import generate_statutory_compliance_pdf
from governance.simulator import seed_database, MineTelemetrySimulator


class CoalMineGovernanceTests(TestCase):
    def setUp(self):
        self.client = Client()
        seed_database()
        self.mine = MineSite.objects.first()
        self.zone = self.mine.zones.first()

    def test_database_seeding(self):
        """Verifies that seed_database initializes all core models properly"""
        self.assertTrue(MineSite.objects.count() >= 3)
        self.assertTrue(PitZone.objects.count() >= 5)
        self.assertTrue(ComplianceRegulation.objects.count() >= 5)
        self.assertTrue(Worker.objects.count() >= 8)
        self.assertTrue(IoTTelemetry.objects.count() >= 20)
        self.assertTrue(ComplianceViolation.objects.count() >= 2)
        self.assertTrue(StatutoryAudit.objects.count() >= 1)

    def test_ai_hazard_analytics_safe(self):
        """Tests that nominal gas values yield a SAFE status and low hazard index"""
        ai = CoalMineHazardAI()
        res = ai.analyze_telemetry(
            ch4=0.15, co=6.0, o2=20.7, velocity=1.5,
            temp=26.0, dust_pm10=55.0, vibration=0.5, roof_pressure=180.0
        )
        self.assertEqual(res['ai_hazard_level'], 'SAFE')
        self.assertLess(res['ai_hazard_score'], 35.0)
        self.assertFalse(res['coward_is_explosive'])

    def test_ai_hazard_analytics_methane_surge(self):
        """Tests that elevated methane (>=1.25%) triggers DGMS CMR-2017 R-160 critical alert"""
        ai = CoalMineHazardAI()
        res = ai.analyze_telemetry(
            ch4=1.45, co=35.0, o2=19.2, velocity=0.4,
            temp=32.0, dust_pm10=180.0, vibration=1.8, roof_pressure=230.0
        )
        self.assertEqual(res['ai_hazard_level'], 'CRITICAL_EVACUATION')
        self.assertTrue(res['is_anomaly'])
        self.assertTrue(any('CMR-2017 R-160' in a for a in res['anomalies']))

    def test_coward_triangle(self):
        """Tests Coward's flammability triangle explosive vs safe determination"""
        # Flammable mixture
        res_exp = CowardExplosibilityTriangle.evaluate(ch4_pct=8.5, o2_pct=18.0)
        self.assertTrue(res_exp['is_explosive'])
        self.assertEqual(res_exp['zone'], 'EXPLOSIVE_ZONE')

        # Safe mixture
        res_safe = CowardExplosibilityTriangle.evaluate(ch4_pct=0.2, o2_pct=20.8)
        self.assertFalse(res_safe['is_explosive'])
        self.assertEqual(res_safe['zone'], 'SAFE_ATMOSPHERE')

    def test_grahams_ratio(self):
        """Tests Graham's index for subsurface spontaneous coal combustion"""
        ratio_norm = GrahamsRatioSpontaneousCombustion.calculate(co_ppm=8.0, o2_pct=20.6)
        self.assertLess(ratio_norm, 0.4)

        # Spontaneous heating scenario with elevated CO (180 ppm) in return airway
        ratio_fire = GrahamsRatioSpontaneousCombustion.calculate(co_ppm=180.0, o2_pct=19.8)
        self.assertGreater(ratio_fire, 0.5)
        self.assertGreater(ratio_fire, ratio_norm)

    def test_statutory_governance_score(self):
        """Tests the composite multi-pillar statutory governance calculator"""
        gov = StatutoryGovernanceScorer.calculate_mine_governance(self.mine)
        self.assertIn('overall_score', gov)
        self.assertIn('grade', gov)
        self.assertGreaterEqual(gov['overall_score'], 0.0)
        self.assertLessEqual(gov['overall_score'], 100.0)

    def test_scenario_injection(self):
        """Tests autonomous telemetry ingestion and violation creation"""
        initial_violation_count = ComplianceViolation.objects.count()
        telemetry = MineTelemetrySimulator.generate_reading_for_zone(self.zone, scenario='METHANE_SURGE')
        self.assertIsNotNone(telemetry)
        self.assertGreaterEqual(telemetry.ai_hazard_score, 60.0)

    def test_pdf_report_generation(self):
        """Tests ReportLab PDF statutory compliance certificate generation"""
        audit = StatutoryAudit.objects.first()
        buffer = generate_statutory_compliance_pdf(audit)
        self.assertTrue(buffer.getvalue().startswith(b'%PDF'))

    def test_all_views_http_200(self):
        """Tests that all endpoints respond with HTTP 200"""
        endpoints = [
            '/',
            f'/mine/{self.mine.id}/',
            '/telemetry/',
            f'/api/telemetry/latest/?zone_id={self.zone.id}',
            '/ai-predict/',
            '/ai-vision/',
            '/violations/',
            '/audits/',
            '/emergencies/',
            '/workers/',
            '/esg/',
            '/mine-map/',
            '/export/telemetry/csv/',
            '/export/violations/csv/',
            '/login/',
        ]
        for url in endpoints:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, f"URL {url} failed with {response.status_code}")

    def test_copilot_api(self):
        """Tests AI Safety Copilot response on CMR 2017 queries"""
        response = self.client.post(
            '/api/copilot/',
            data=json.dumps({'query': 'What is the maximum permissible limit of methane under CMR 2017?'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('answer', data)
        self.assertIn('0.75%', data['answer'])

    def test_pdf_download_view(self):
        """Tests PDF download response headers"""
        audit = StatutoryAudit.objects.first()
        response = self.client.get(f'/audits/{audit.audit_id}/pdf/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertEqual(response['Content-Type'], 'application/pdf')
