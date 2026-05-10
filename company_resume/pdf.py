from playwright.sync_api import sync_playwright


def create_pdf_with_links():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        
        # Read HTML content from file
        html_file_path = 'resume.html'  # Replace with your HTML file path
        
        try:
            with open(html_file_path, 'r', encoding='utf-8') as file:
                html_content = file.read()
        except FileNotFoundError:
            print(f"Error: HTML file '{html_file_path}' not found!")
            browser.close()
            return
        except Exception as e:
            print(f"Error reading HTML file: {e}")
            browser.close()
            return
        
        # Add CSS to remove default browser margins/padding
        css_reset = """
        <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            margin: 0 !important;
            padding: 0 !important;
        }
        @page {
            margin: 8mm 0 0 0 !important;
        }
        </style>
        """
        
        # Insert CSS at the beginning of the HTML content
        if '<head>' in html_content:
            html_content = html_content.replace('<head>', f'<head>{css_reset}')
        else:
            html_content = f'{css_reset}{html_content}'
        
        page.set_content(html_content, wait_until='networkidle')
        page.wait_for_timeout(2000)
        
        # PDF generation with minimal margins
        page.pdf(
            path='Sarthak Khokhar Resume.pdf',
            format='A4',
            margin={
                'top': '7mm',    # Changed from 10mm to 8mm
                'right': '0mm',
                'bottom': '0mm',
                'left': '0mm'
            },
            print_background=True,
            prefer_css_page_size=False,  # Changed to False for better control
            display_header_footer=False,
            scale=1.0
        )
        browser.close()
        print("PDF generated with 7mm top margin only!")


create_pdf_with_links()
