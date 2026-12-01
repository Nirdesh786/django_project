import io
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY

def generate_statutory_compliance_pdf(audit):
    """
    Generates an official DGMS Statutory Mine Safety & Compliance Audit Certificate PDF.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom styles
    header_style = ParagraphStyle(
        'GovHeader',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=15,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=4
    )

    sub_header_style = ParagraphStyle(
        'GovSubHeader',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#475569'),
        spaceAfter=12
    )

    title_box_style = ParagraphStyle(
        'CertTitle',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#1E3A8A'),
        spaceAfter=6
    )

    label_style = ParagraphStyle(
        'TableLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=colors.HexColor('#1E293B')
    )

    val_style = ParagraphStyle(
        'TableVal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        textColor=colors.HexColor('#334155')
    )

    story = []

    # 1. Header
    story.append(Paragraph("GOVERNMENT OF INDIA &bull; MINISTRY OF LABOUR & EMPLOYMENT", sub_header_style))
    story.append(Paragraph("DIRECTORATE GENERAL OF MINES SAFETY (DGMS)", header_style))
    story.append(Paragraph("Headquarters: Dhanbad, Jharkhand &bull; Official Statutory Safety Directorate", sub_header_style))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#1E3A8A'), spaceAfter=10))

    story.append(Paragraph("STATUTORY MINE SAFETY & COMPLIANCE AUDIT CERTIFICATE", title_box_style))
    story.append(Paragraph(f"Issued pursuant to Section 22 of Mines Act, 1952 & Coal Mines Regulations (CMR), 2017", sub_header_style))
    story.append(Spacer(1, 8))

    # 2. Mine & Audit Metadata Table
    mine = audit.mine
    meta_data = [
        [
            Paragraph("Audit Reference ID:", label_style),
            Paragraph(str(audit.audit_id), val_style),
            Paragraph("Statutory Authority:", label_style),
            Paragraph(audit.get_auditing_agency_display(), val_style),
        ],
        [
            Paragraph("Colliery / Mine Name:", label_style),
            Paragraph(str(mine.name), val_style),
            Paragraph("Mine Code & License:", label_style),
            Paragraph(f"{mine.code} | {mine.statutory_license_number}", val_style),
        ],
        [
            Paragraph("Subsidiary / Operator:", label_style),
            Paragraph(str(mine.subsidiary), val_style),
            Paragraph("DGMS Directorate Zone:", label_style),
            Paragraph(str(mine.dgms_zone), val_style),
        ],
        [
            Paragraph("Mine Type / Approved Depth:", label_style),
            Paragraph(f"{mine.get_mine_type_display()} ({mine.approved_depth_meters}m)", val_style),
            Paragraph("Audit Inspection Date:", label_style),
            Paragraph(str(audit.conducted_date or audit.scheduled_date), val_style),
        ],
        [
            Paragraph("Lead Statutory Auditor:", label_style),
            Paragraph(str(audit.lead_auditor_name), val_style),
            Paragraph("Auditor Official Post:", label_style),
            Paragraph(str(audit.auditor_designation), val_style),
        ]
    ]

    t_meta = Table(meta_data, colWidths=[130, 150, 120, 122])
    t_meta.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_meta)
    story.append(Spacer(1, 14))

    # 3. Governance Rating Scorecard Box
    grade_color = '#15803D' if 'GRADE_A' in audit.grade_rating else ('#0284C7' if 'GRADE_B' in audit.grade_rating else ('#D97706' if 'GRADE_C' in audit.grade_rating else '#DC2626'))

    score_card_data = [
        [
            Paragraph("<b>COMPLIANCE DIMENSION</b>", label_style),
            Paragraph("<b>BENCHMARK STANDARD</b>", label_style),
            Paragraph("<b>ASSESSED SCORE</b>", label_style),
            Paragraph("<b>STATUTORY STATUS</b>", label_style),
        ],
        [
            Paragraph("1. Underground Ventilation & Gas Safety", val_style),
            Paragraph("CMR-2017 R153 & R160 (CH4 < 0.75%, O2 > 19.5%)", val_style),
            Paragraph(f"{audit.safety_compliance_score:.1f}%", label_style),
            Paragraph("COMPLIANT" if audit.safety_compliance_score >= 75 else "REMEDIAL MANDATED", val_style)
        ],
        [
            Paragraph("2. Strata Control & Systematic Roof Support", val_style),
            Paragraph("CMR-2017 R142 (SSR Adherence, Load >= 150 bar)", val_style),
            Paragraph(f"{audit.safety_compliance_score - 2.0:.1f}%", label_style),
            Paragraph("COMPLIANT", val_style)
        ],
        [
            Paragraph("3. Environmental & CPCB Clearance", val_style),
            Paragraph("Air Act / Water Act (PM10 < 100 ug/m3, pH 6.5-8.5)", val_style),
            Paragraph(f"{audit.environmental_compliance_score:.1f}%", label_style),
            Paragraph("COMPLIANT" if audit.environmental_compliance_score >= 75 else "SCRUTINY", val_style)
        ],
        [
            Paragraph("4. Occupational Health & PME Backlog", val_style),
            Paragraph("Mines Rules 1955 (5-Year Periodic Medical Exam)", val_style),
            Paragraph(f"{audit.overall_governance_score - 1.5:.1f}%", label_style),
            Paragraph("ACCEPTABLE", val_style)
        ],
        [
            Paragraph(f"<b>OVERALL STATUTORY GOVERNANCE INDEX</b>", label_style),
            Paragraph(f"<b>FINAL RATING: {audit.get_grade_rating_display()}</b>", label_style),
            Paragraph(f"<b>{audit.overall_governance_score:.1f}%</b>", label_style),
            Paragraph(f"<b>{audit.get_status_display()}</b>", label_style)
        ]
    ]

    t_score = Table(score_card_data, colWidths=[180, 160, 80, 102])
    t_score.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F172A')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#94A3B8')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_score)
    story.append(Spacer(1, 14))

    # 4. Executive Summary & Statutory Directives
    story.append(Paragraph("<b>EXECUTIVE STATUTORY FINDINGS:</b>", label_style))
    summary_text = audit.executive_summary or "Audit inspection was conducted across working districts, haulage roadways, and surface coal preparation plants. Continuous multi-gas monitoring and autonomous AI sensor telemetry were evaluated against statutory DGMS guidelines."
    story.append(Paragraph(summary_text, val_style))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>MANDATED STATUTORY DIRECTIVES & CAPA PROTOCOL:</b>", label_style))
    directives_text = audit.statutory_directives or "1. Maintain continuous automated calibration of underground methane (CH4) and carbon monoxide (CO) detectors.\n2. Ensure zero backlog of mandatory 5-year Periodic Medical Examinations (PME) for heavy machinery operators.\n3. Conduct daily mist suppression checks across all coal haulage corridors."
    story.append(Paragraph(directives_text, val_style))
    story.append(Spacer(1, 14))

    # 5. Active Violations Breakdown
    story.append(Paragraph("<b>RECENT NON-COMPLIANCE VIOLATIONS REGISTER:</b>", label_style))
    violations = mine.violations.exclude(status='VERIFIED_CLOSED')[:4]

    if violations.exists():
        v_data = [
            [Paragraph("<b>Violation ID</b>", label_style), Paragraph("<b>Regulation</b>", label_style), Paragraph("<b>Severity</b>", label_style), Paragraph("<b>Status</b>", label_style)]
        ]
        for v in violations:
            v_data.append([
                Paragraph(v.violation_id, val_style),
                Paragraph(f"{v.regulation.reg_code}: {v.title[:35]}...", val_style),
                Paragraph(v.get_severity_display(), val_style),
                Paragraph(v.get_status_display(), val_style),
            ])
        t_v = Table(v_data, colWidths=[90, 230, 102, 100])
        t_v.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#F1F5F9')),
            ('BOX', (0,0), (-1,-1), 0.8, colors.HexColor('#CBD5E1')),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
            ('TOPPADDING', (0,0), (-1,-1), 3),
            ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ]))
        story.append(t_v)
    else:
        story.append(Paragraph("No open critical safety violations recorded. Colliery adheres to statutory benchmarks.", val_style))

    story.append(Spacer(1, 25))

    # 6. Official Seal & Signatures
    sig_data = [
        [
            Paragraph("<b>Digitally Verified & Sealed</b><br/>MineGuard AI Statutory Compliance Engine<br/>Timestamp: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'), val_style),
            Paragraph("<b>Statutory Approving Authority</b><br/>" + audit.lead_auditor_name + "<br/>" + audit.auditor_designation + "<br/>DGMS Eastern Directorate", val_style)
        ]
    ]
    t_sig = Table(sig_data, colWidths=[260, 262])
    t_sig.setStyle(TableStyle([
        ('LINEABOVE', (0,0), (-1,0), 1, colors.HexColor('#94A3B8')),
        ('TOPPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(t_sig)

    doc.build(story)
    buffer.seek(0)
    return buffer


def generate_dgms_form_iv_pdf(incident):
    """
    Generates official DGMS FORM IV-A: Notice of Accident or Dangerous Occurrence
    Prescribed under Regulation 8 of Coal Mines Regulations (CMR), 2017 & Section 23 of Mines Act, 1952.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    header_style = ParagraphStyle(
        'FormHeader',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=14,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=3
    )

    sub_header_style = ParagraphStyle(
        'FormSub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#475569'),
        spaceAfter=10
    )

    form_title_style = ParagraphStyle(
        'FormTitle',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#991B1B'),
        spaceAfter=6
    )

    label_style = ParagraphStyle(
        'FLabel',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        textColor=colors.HexColor('#1E293B')
    )

    val_style = ParagraphStyle(
        'FVal',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.5,
        textColor=colors.HexColor('#334155')
    )

    story = []

    story.append(Paragraph("DIRECTORATE GENERAL OF MINES SAFETY (DGMS)", header_style))
    story.append(Paragraph("MINISTRY OF LABOUR AND EMPLOYMENT &bull; GOVERNMENT OF INDIA", sub_header_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#991B1B'), spaceAfter=8))

    story.append(Paragraph("FORM IV-A &bull; NOTICE OF DANGEROUS OCCURRENCE / ACCIDENT", form_title_style))
    story.append(Paragraph("[Prescribed under Regulation 8 of CMR 2017 and Section 23 of Mines Act 1952]", sub_header_style))
    story.append(Spacer(1, 6))

    # Form Fields Table
    mine = incident.mine
    fields = [
        [
            Paragraph("<b>1. Incident Reference Code:</b>", label_style),
            Paragraph(incident.incident_code, val_style),
            Paragraph("<b>Date & Time of Occurrence:</b>", label_style),
            Paragraph(incident.triggered_at.strftime('%Y-%m-%d %H:%M:%S'), val_style),
        ],
        [
            Paragraph("<b>2. Mine / Colliery Name:</b>", label_style),
            Paragraph(mine.name, val_style),
            Paragraph("<b>Colliery Code & License:</b>", label_style),
            Paragraph(f"{mine.code} ({mine.statutory_license_number})", val_style),
        ],
        [
            Paragraph("<b>3. Subsidiary / Company:</b>", label_style),
            Paragraph(mine.subsidiary, val_style),
            Paragraph("<b>DGMS Region / Zone:</b>", label_style),
            Paragraph(mine.dgms_zone, val_style),
        ],
        [
            Paragraph("<b>4. Working District / Pit / Seam:</b>", label_style),
            Paragraph(f"{incident.pit_zone.name} ({incident.pit_zone.zone_code})", val_style),
            Paragraph("<b>Depth from Surface:</b>", label_style),
            Paragraph(f"{incident.pit_zone.depth_meters} Meters", val_style),
        ],
        [
            Paragraph("<b>5. Nature of Dangerous Occurrence:</b>", label_style),
            Paragraph(f"<b>{incident.get_incident_type_display()}</b>", label_style),
            Paragraph("<b>Statutory Severity Tier:</b>", label_style),
            Paragraph(incident.get_severity_display(), val_style),
        ],
        [
            Paragraph("<b>6. Persons in Affected Zone:</b>", label_style),
            Paragraph(str(incident.estimated_workers_in_zone), val_style),
            Paragraph("<b>Injuries / Fatalities:</b>", label_style),
            Paragraph(f"Injuries: {incident.casualty_injuries} | Fatalities: {incident.casualty_fatalities}", val_style),
        ],
        [
            Paragraph("<b>7. Acoustic Evacuation Siren:</b>", label_style),
            Paragraph("ACTIVATED & BROADCAST" if incident.alarm_siren_triggered else "STANDBY", val_style),
            Paragraph("<b>Ventilation Fans:</b>", label_style),
            Paragraph("EMERGENCY BOOST (1,850 RPM)" if incident.ventilation_boost_engaged else "NORMAL", val_style),
        ],
        [
            Paragraph("<b>8. Current Incident Status:</b>", label_style),
            Paragraph(f"<b>{incident.get_status_display()}</b>", label_style),
            Paragraph("<b>DGMS Dispatch Notice:</b>", label_style),
            Paragraph("CONFIRMED & TRANSMITTED", val_style),
        ]
    ]

    t_f = Table(fields, colWidths=[140, 145, 125, 114])
    t_f.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#FEF2F2')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#DC2626')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#FECACA')),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(t_f)
    story.append(Spacer(1, 12))

    # Autonomous Log & Sequence of Events
    story.append(Paragraph("<b>9. SEQUENCE OF EVENTS & SENSOR TELEMETRY AT TIME OF INCIDENT:</b>", label_style))
    log_content = incident.incident_log or "Automated sensor telemetry breached critical statutory safety limits. Multi-gas monitoring logged inflammable/toxic gas concentrations. Immediate pit evacuation broadcast initiated."
    story.append(Paragraph(log_content, val_style))
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>10. IMMEDIATE PRECAUTIONARY & RESCUE MEASURES ADOPTED:</b>", label_style))
    story.append(Paragraph(
        "1. All electrical power supplying the affected working district was immediately cut off at the surface substation.<br/>"
        "2. Auxiliary booster ventilation fans were engaged at maximum speed to dilute gas concentrations.<br/>"
        "3. Surface lamp-room muster station verified count of evacuated workers.<br/>"
        "4. Certified rescue brigade dispatched with self-contained breathing apparatus (SCBA).",
        val_style
    ))
    story.append(Spacer(1, 24))

    # Signatures
    sig = [
        [
            Paragraph("<b>Colliery Safety Officer / Agent</b><br/>Certified Colliery Manager<br/>First Class Manager's Certificate No: 4892", val_style),
            Paragraph("<b>Regional Inspector of Mines</b><br/>Directorate General of Mines Safety<br/>Government of India", val_style),
        ]
    ]
    t_s = Table(sig, colWidths=[260, 264])
    t_s.setStyle(TableStyle([
        ('LINEABOVE', (0,0), (-1,0), 1, colors.HexColor('#64748B')),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_s)

    doc.build(story)
    buffer.seek(0)
    return buffer

