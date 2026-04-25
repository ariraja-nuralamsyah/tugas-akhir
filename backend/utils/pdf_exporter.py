"""
PDF Exporter Utility
Generates professional PDF reports with summary, insights, chart, top products, and monthly summary
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfgen import canvas
from io import BytesIO
from datetime import datetime
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend
import matplotlib.pyplot as plt
import base64


class PDFExporter:
    """Utility class for exporting financial reports to PDF"""
    
    # Professional blue/gray color scheme
    PRIMARY_BLUE = colors.HexColor('#2563EB')  # Blue-600
    DARK_GRAY = colors.HexColor('#4A5568')     # Gray-700
    LIGHT_GRAY = colors.HexColor('#E5E7EB')    # Gray-200
    GREEN = colors.HexColor('#10B981')         # Green-500
    RED = colors.HexColor('#EF4444')           # Red-500
    
    def __init__(self, yearly_data, year):
        """
        Initialize exporter with yearly data
        
        Args:
            yearly_data: Dictionary containing yearly report data
            year: Year for the report
        """
        self.data = yearly_data
        self.year = year
        self.buffer = BytesIO()
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=self.PRIMARY_BLUE,
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Heading style
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=self.DARK_GRAY,
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        ))
        
        # Subheading style
        self.styles.add(ParagraphStyle(
            name='CustomSubheading',
            parent=self.styles['Heading3'],
            fontSize=12,
            textColor=self.DARK_GRAY,
            spaceAfter=8,
            spaceBefore=10,
            fontName='Helvetica-Bold'
        ))
        
        # Body style
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.black,
            spaceAfter=6,
            fontName='Helvetica'
        ))
    
    def generate(self):
        """
        Generate complete PDF report
        
        Returns:
            BytesIO: PDF file in memory
        """
        doc = SimpleDocTemplate(
            self.buffer,
            pagesize=A4,
            rightMargin=50,
            leftMargin=50,
            topMargin=50,
            bottomMargin=50
        )
        
        # Build story (content)
        story = []
        
        # 1. Title Page
        story.extend(self._create_title_page())
        
        # 2. Summary Section
        story.extend(self._create_summary_section())
        
        # 3. Insights Section
        story.extend(self._create_insights_section())
        
        # 4. Chart Image
        story.extend(self._create_chart_section())
        
        # 5. Top 10 Products
        story.extend(self._create_top_products_section())
        
        # 6. Monthly Transaction Summary
        story.extend(self._create_monthly_summary_section())
        
        # Build PDF
        doc.build(story, onFirstPage=self._add_page_number, onLaterPages=self._add_page_number)
        
        self.buffer.seek(0)
        return self.buffer
    
    def _add_page_number(self, canvas, doc):
        """Add page number to footer"""
        page_num = canvas.getPageNumber()
        text = f"Page {page_num}"
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        canvas.setFillColor(colors.gray)
        canvas.drawRightString(A4[0] - 50, 30, text)
        canvas.restoreState()
    
    def _create_title_page(self):
        """Create title page"""
        story = []
        
        # Title
        title = Paragraph(
            f"<b>FINANCIAL REPORT</b><br/>{self.year}",
            self.styles['CustomTitle']
        )
        story.append(title)
        story.append(Spacer(1, 0.3 * inch))
        
        # Generated date
        generated_text = Paragraph(
            f"<i>Generated on {datetime.now().strftime('%B %d, %Y')}</i>",
            self.styles['CustomBody']
        )
        story.append(generated_text)
        story.append(Spacer(1, 0.5 * inch))
        
        return story
    
    def _create_summary_section(self):
        """Create summary section with key metrics"""
        story = []
        
        # Section heading
        heading = Paragraph("📊 EXECUTIVE SUMMARY", self.styles['CustomHeading'])
        story.append(heading)
        story.append(Spacer(1, 0.2 * inch))
        
        summary = self.data.get('summary', {})
        
        # Summary table
        data = [
            ['Metric', 'Value'],
            ['Total Income', self._format_currency(summary.get('total_income', 0))],
            ['Total Expense', self._format_currency(summary.get('total_expense', 0))],
            ['Net Balance', self._format_currency(summary.get('balance', 0))],
            ['Total Transactions', str(summary.get('transaction_count', 0))],
            ['Income Transactions', str(summary.get('income_count', 0))],
            ['Expense Transactions', str(summary.get('expense_count', 0))],
            ['Savings Rate', f"{summary.get('savings_rate', 0)}%"],
        ]
        
        table = Table(data, colWidths=[3 * inch, 3 * inch])
        table.setStyle(TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), self.DARK_GRAY),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            
            # Data rows
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),
            ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, self.LIGHT_GRAY),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        story.append(table)
        story.append(Spacer(1, 0.3 * inch))
        
        return story
    
    def _create_insights_section(self):
        """Create insights section with key findings"""
        story = []
        
        # Section heading
        heading = Paragraph("💡 KEY INSIGHTS", self.styles['CustomHeading'])
        story.append(heading)
        story.append(Spacer(1, 0.1 * inch))
        
        summary = self.data.get('summary', {})
        highest_income = self.data.get('highest_income_month', {})
        highest_expense = self.data.get('highest_expense_month', {})
        
        # Generate insights
        insights = []
        
        # Balance insight
        balance = summary.get('balance', 0)
        if balance > 0:
            insights.append(f"✓ Positive net balance of {self._format_currency(balance)} achieved this year.")
        else:
            insights.append(f"⚠ Negative net balance of {self._format_currency(abs(balance))} recorded this year.")
        
        # Savings rate insight
        savings_rate = summary.get('savings_rate', 0)
        if savings_rate >= 20:
            insights.append(f"✓ Excellent savings rate of {savings_rate}% maintained throughout the year.")
        elif savings_rate >= 10:
            insights.append(f"✓ Good savings rate of {savings_rate}% achieved this year.")
        else:
            insights.append(f"⚠ Low savings rate of {savings_rate}%. Consider reducing expenses.")
        
        # Best month insight
        if highest_income:
            insights.append(f"✓ Highest income of {self._format_currency(highest_income.get('amount', 0))} recorded in {highest_income.get('month_name', 'N/A')}.")
        
        # Expense insight
        if highest_expense:
            insights.append(f"⚠ Highest expense of {self._format_currency(highest_expense.get('amount', 0))} occurred in {highest_expense.get('month_name', 'N/A')}.")
        
        # Transaction volume insight
        total_trans = summary.get('transaction_count', 0)
        avg_per_month = total_trans / 12 if total_trans > 0 else 0
        insights.append(f"• Average of {int(avg_per_month)} transactions per month recorded.")
        
        # Add insights as paragraphs
        for insight in insights:
            p = Paragraph(insight, self.styles['CustomBody'])
            story.append(p)
            story.append(Spacer(1, 0.05 * inch))
        
        story.append(Spacer(1, 0.2 * inch))
        
        return story
    
    def _create_chart_section(self):
        """Create chart section with monthly trend"""
        story = []
        
        # Section heading
        heading = Paragraph("📈 MONTHLY TREND", self.styles['CustomHeading'])
        story.append(heading)
        story.append(Spacer(1, 0.2 * inch))
        
        # Generate chart
        chart_buffer = self._generate_monthly_chart()
        if chart_buffer:
            img = Image(chart_buffer, width=6 * inch, height=3.5 * inch)
            story.append(img)
            story.append(Spacer(1, 0.3 * inch))
        
        return story
    
    def _generate_monthly_chart(self):
        """Generate monthly trend chart using matplotlib"""
        try:
            monthly_breakdown = self.data.get('monthly_breakdown', [])
            if not monthly_breakdown:
                return None
            
            # Extract data
            months = [m['month_name'][:3] for m in monthly_breakdown]
            income = [m['total_income'] for m in monthly_breakdown]
            expense = [m['total_expense'] for m in monthly_breakdown]
            
            # Create figure
            fig, ax = plt.subplots(figsize=(10, 6))
            
            x = range(len(months))
            width = 0.35
            
            # Create bars
            bars1 = ax.bar([i - width/2 for i in x], income, width, label='Income', color='#10B981')
            bars2 = ax.bar([i + width/2 for i in x], expense, width, label='Expense', color='#EF4444')
            
            # Customize chart
            ax.set_xlabel('Month', fontsize=11, fontweight='bold')
            ax.set_ylabel('Amount (IDR)', fontsize=11, fontweight='bold')
            ax.set_title(f'Monthly Income vs Expense - {self.year}', fontsize=14, fontweight='bold', color='#2563EB')
            ax.set_xticks(x)
            ax.set_xticklabels(months, rotation=45, ha='right')
            ax.legend(loc='upper left', fontsize=10)
            ax.grid(axis='y', alpha=0.3, linestyle='--')
            
            # Format y-axis
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{int(x/1000000)}M' if x >= 1000000 else f'{int(x/1000)}K'))
            
            plt.tight_layout()
            
            # Save to buffer
            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
            buffer.seek(0)
            plt.close()
            
            return buffer
            
        except Exception as e:
            print(f"Error generating chart: {e}")
            return None
    
    def _create_top_products_section(self):
        """Create top 10 products section"""
        story = []
        
        top_products = self.data.get('top_products', [])
        if not top_products:
            return story
        
        # Section heading
        heading = Paragraph("🏆 TOP 10 PRODUCTS", self.styles['CustomHeading'])
        story.append(heading)
        story.append(Spacer(1, 0.2 * inch))
        
        # Table data
        data = [['Rank', 'Product Name', 'Qty Sold', 'Revenue', 'Trans']]
        
        for index, product in enumerate(top_products[:10], 1):
            data.append([
                str(index),
                product['product_name'][:30],  # Truncate long names
                str(product['quantity_sold']),
                self._format_currency(product['revenue']),
                str(product['transaction_count'])
            ])
        
        # Create table
        table = Table(data, colWidths=[0.6 * inch, 2.5 * inch, 1 * inch, 1.5 * inch, 0.8 * inch])
        table.setStyle(TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), self.DARK_GRAY),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            
            # Data rows
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),  # Rank
            ('ALIGN', (1, 1), (1, -1), 'LEFT'),    # Product name
            ('ALIGN', (2, 1), (-1, -1), 'RIGHT'),  # Numbers
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, self.LIGHT_GRAY),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(table)
        story.append(Spacer(1, 0.3 * inch))
        
        return story
    
    def _create_monthly_summary_section(self):
        """Create monthly transaction summary section"""
        story = []
        
        # Section heading
        heading = Paragraph("📅 MONTHLY SUMMARY", self.styles['CustomHeading'])
        story.append(heading)
        story.append(Spacer(1, 0.2 * inch))
        
        monthly_breakdown = self.data.get('monthly_breakdown', [])
        summary = self.data.get('summary', {})
        
        # Table data
        data = [['Month', 'Income', 'Expense', 'Balance']]
        
        for month_data in monthly_breakdown:
            data.append([
                month_data['month_name'],
                self._format_currency(month_data['total_income']),
                self._format_currency(month_data['total_expense']),
                self._format_currency(month_data['balance'])
            ])
        
        # Add total row
        data.append([
            'TOTAL',
            self._format_currency(summary.get('total_income', 0)),
            self._format_currency(summary.get('total_expense', 0)),
            self._format_currency(summary.get('balance', 0))
        ])
        
        # Create table
        table = Table(data, colWidths=[1.5 * inch, 1.5 * inch, 1.5 * inch, 1.5 * inch])
        table.setStyle(TableStyle([
            # Header row
            ('BACKGROUND', (0, 0), (-1, 0), self.DARK_GRAY),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            
            # Data rows
            ('BACKGROUND', (0, 1), (-1, -2), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -2), colors.black),
            ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -2), 9),
            ('ALIGN', (0, 1), (0, -2), 'LEFT'),
            ('ALIGN', (1, 1), (-1, -2), 'RIGHT'),
            
            # Total row
            ('BACKGROUND', (0, -1), (-1, -1), self.LIGHT_GRAY),
            ('TEXTCOLOR', (0, -1), (-1, -1), colors.black),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 10),
            ('ALIGN', (0, -1), (0, -1), 'LEFT'),
            ('ALIGN', (1, -1), (-1, -1), 'RIGHT'),
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, self.LIGHT_GRAY),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(table)
        story.append(Spacer(1, 0.3 * inch))
        
        return story
    
    def _format_currency(self, amount):
        """Format amount as IDR currency"""
        if amount >= 1000000000:
            return f"Rp {amount/1000000000:.1f}B"
        elif amount >= 1000000:
            return f"Rp {amount/1000000:.1f}M"
        elif amount >= 1000:
            return f"Rp {amount/1000:.0f}K"
        return f"Rp {amount:,.0f}"
