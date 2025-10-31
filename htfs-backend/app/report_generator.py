"""
HFTS Credit Assessment Report Generator
Generates professional PDF reports for farmer creditworthiness assessments
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
import markdown2
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics import renderPDF

from .models import TrustScoreResponse, FarmerInput

# Create reports directory
REPORTS_DIR = Path(__file__).parent.parent / 'reports'
REPORTS_DIR.mkdir(exist_ok=True)

class HFTSReportGenerator:
    """Generate professional PDF reports for HFTS credit assessments"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom styles for HFTS branding"""
        # HFTS Brand Colors
        self.primary_color = colors.HexColor('#004643')
        self.secondary_color = colors.HexColor('#0f3460')
        self.success_color = colors.HexColor('#166534')
        self.warning_color = colors.HexColor('#92400e')
        self.danger_color = colors.HexColor('#991b1b')
        
        # Custom styles
        self.styles.add(ParagraphStyle(
            name='HFTSTitle',
            parent=self.styles['Heading1'],
            fontSize=28,
            textColor=self.primary_color,
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='HFTSSubtitle',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=self.secondary_color,
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName='Helvetica'
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=self.primary_color,
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='DecisionApproved',
            parent=self.styles['Normal'],
            fontSize=20,
            textColor=self.success_color,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold',
            spaceAfter=10
        ))
        
        self.styles.add(ParagraphStyle(
            name='DecisionReview',
            parent=self.styles['Normal'],
            fontSize=20,
            textColor=self.warning_color,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold',
            spaceAfter=10
        ))
        
        self.styles.add(ParagraphStyle(
            name='DecisionRejected',
            parent=self.styles['Normal'],
            fontSize=20,
            textColor=self.danger_color,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold',
            spaceAfter=10
        ))
    
    def _create_header(self, story: list):
        """Add report header"""
        story.append(Paragraph("🌾 HFTS Credit Assessment Report", self.styles['HFTSTitle']))
        story.append(Paragraph("Farmer Creditworthiness Analysis", self.styles['HFTSSubtitle']))
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", 
                              ParagraphStyle('DateStyle', parent=self.styles['Normal'], 
                                           alignment=TA_CENTER, textColor=colors.grey, fontSize=10)))
        story.append(Spacer(1, 0.4*inch))
    
    def _create_farmer_profile(self, story: list, farmer_data: FarmerInput):
        """Add farmer profile section"""
        story.append(Paragraph("Farmer Profile", self.styles['SectionHeader']))
        
        # Farmer basic info
        profile_data = [
            ['Farmer ID', farmer_data.farmer_id],
            ['Assessment Date', datetime.now().strftime('%Y-%m-%d')],
        ]
        
        # Key metrics
        profile_data.extend([
            ['Farm Size', f"{farmer_data.farm_size} acres"],
            ['Land Value', f"{farmer_data.land_value:,.0f} KES"],
            ['Annual Net Income', f"{farmer_data.net_income:,.0f} KES"],
            ['Account Age', f"{farmer_data.account_age_months} months"],
        ])
        
        table = Table(profile_data, colWidths=[2.5*inch, 3*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f8f9fa')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
    
    def _create_decision_summary(self, story: list, result: TrustScoreResponse):
        """Add loan decision summary"""
        story.append(Paragraph("Loan Decision", self.styles['SectionHeader']))
        
        # Decision status with color coding
        decision_style = 'DecisionApproved'
        if result.approval_decision == 'MANUAL_REVIEW':
            decision_style = 'DecisionReview'
        elif result.approval_decision == 'REJECTED':
            decision_style = 'DecisionRejected'
        
        story.append(Paragraph(result.approval_decision, self.styles[decision_style]))
        story.append(Paragraph(f"Default Risk: {result.default_probability*100:.1f}%", 
                              self.styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
        
        # Loan terms (if approved)
        if result.approval_decision == 'APPROVED':
            loan_data = [
                ['Recommended Loan Amount', f"{result.recommended_loan_amount_kes:,} KES"],
                ['Interest Rate (Annual)', f"{result.interest_rate_annual}%"],
                ['Loan Term', f"{result.loan_term_months} months"],
                ['Repayment Score', f"{result.repayment_score*100:.1f}%"],
                ['Model Confidence', f"{result.repayment_confidence*100:.1f}%"],
            ]
            
            table = Table(loan_data, colWidths=[2.5*inch, 3*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#dcfce7')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ]))
            
            story.append(table)
        
        story.append(Spacer(1, 0.3*inch))
    
    def _create_risk_analysis(self, story: list, farmer_data: FarmerInput, result: TrustScoreResponse):
        """Add detailed risk factor analysis"""
        story.append(Paragraph("Risk Factor Analysis", self.styles['SectionHeader']))
        
        # Feature analysis table
        features_data = [
            ['Risk Factor', 'Value', 'Score', 'Impact'],
            ['Payment Consistency', f"{farmer_data.bill_payment_consistency*100:.1f}%", 
             self._get_score_rating(farmer_data.bill_payment_consistency), 'High Impact'],
            ['Farm Efficiency', f"{farmer_data.farm_efficiency:.1f}/10", 
             self._get_score_rating(farmer_data.farm_efficiency/10), 'High Impact'],
            ['Financial Stability', f"{farmer_data.mpesa_average_balance:,.0f} KES", 
             self._get_score_rating(min(farmer_data.mpesa_average_balance/50000, 1.0)), 'High Impact'],
            ['Credit Score (SACCO)', f"{farmer_data.sacco_score_institutional:.0f}", 
             self._get_score_rating((farmer_data.sacco_score_institutional-300)/550), 'Medium Impact'],
            ['Crop Health (NDVI)', f"{farmer_data.ndvi:.2f}", 
             self._get_score_rating((farmer_data.ndvi+1)/2), 'Medium Impact'],
            ['Drought Risk', f"{farmer_data.drought_risk*100:.1f}%", 
             self._get_score_rating(1-farmer_data.drought_risk), 'Medium Impact'],
        ]
        
        table = Table(features_data, colWidths=[2*inch, 1.5*inch, 1*inch, 1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), self.primary_color),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
        ]))
        
        story.append(table)
        story.append(Spacer(1, 0.3*inch))
        
        # Primary risk factors
        if result.primary_risk_factors:
            story.append(Paragraph("Key Decision Factors", self.styles['Heading3']))
            for factor in result.primary_risk_factors[:3]:  # Top 3
                impact_text = "Positive" if factor.impact < 0 else "Negative"
                impact_color = self.success_color if factor.impact < 0 else self.danger_color
                story.append(Paragraph(
                    f"• <b>{factor.feature.replace('_', ' ').title()}</b>: {impact_text} impact ({abs(factor.impact):.3f})",
                    ParagraphStyle('FactorStyle', parent=self.styles['Normal'], 
                                 textColor=impact_color, leftIndent=20)
                ))
            story.append(Spacer(1, 0.2*inch))
    
    def _get_score_rating(self, normalized_score: float) -> str:
        """Convert normalized score to rating"""
        if normalized_score >= 0.8:
            return "Excellent"
        elif normalized_score >= 0.6:
            return "Good"
        elif normalized_score >= 0.4:
            return "Fair"
        else:
            return "Poor"
    
    def _create_footer(self, story: list):
        """Add report footer"""
        story.append(Spacer(1, 0.5*inch))
        story.append(Paragraph(
            "<i>This report was generated by the HFTS (Holistic Farmer Trust Scoring) system using machine learning algorithms. "
            "The assessment is based on multiple data sources including financial history, agricultural productivity, "
            "and environmental factors. This report is for informational purposes and should be used as part of a "
            "comprehensive credit evaluation process.</i>",
            ParagraphStyle('DisclaimerStyle', parent=self.styles['Normal'],
                         fontSize=9, textColor=colors.grey, alignment=TA_CENTER)
        ))
        
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(
            f"Generated by HFTS v1.0 | Report ID: {datetime.now().strftime('%Y%m%d_%H%M%S')}",
            ParagraphStyle('FooterStyle', parent=self.styles['Normal'],
                         fontSize=8, textColor=colors.grey, alignment=TA_CENTER)
        ))
    
    def generate_report(self, farmer_data: FarmerInput, result: TrustScoreResponse) -> Dict[str, Any]:
        """Generate complete PDF report"""
        try:
            # Generate filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"hfts_report_{farmer_data.farmer_id}_{timestamp}.pdf"
            filepath = REPORTS_DIR / filename
            
            # Create PDF document
            doc = SimpleDocTemplate(
                str(filepath), 
                pagesize=letter,
                rightMargin=72, leftMargin=72,
                topMargin=72, bottomMargin=72
            )
            
            # Build story
            story = []
            
            self._create_header(story)
            self._create_farmer_profile(story, farmer_data)
            self._create_decision_summary(story, result)
            self._create_risk_analysis(story, farmer_data, result)
            self._create_footer(story)
            
            # Build PDF
            doc.build(story)
            
            return {
                "success": True,
                "filename": filename,
                "filepath": str(filepath),
                "download_url": f"/api/v1/reports/{filename}",
                "message": "Credit assessment report generated successfully"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"Failed to generate report: {str(e)}"
            }

# Global instance
_report_generator = None

def get_report_generator() -> HFTSReportGenerator:
    """Get global report generator instance"""
    global _report_generator
    if _report_generator is None:
        _report_generator = HFTSReportGenerator()
    return _report_generator