"""إصلاح النصوص العربية على سايت متثبّت بالفعل — من غير أي إعادة تثبيت.

الطريقة:
    cd ~/frappe/frappe-bench
    curl -fsSL https://raw.githubusercontent.com/saifelsheikh300/erpnext-16/main/customizations/apply-arabic-fixes.py -o apps/frappe/frappe/_ar_fix.py
    bench --site site1.local execute frappe._ar_fix.run
    rm -f apps/frappe/frappe/_ar_fix.py

بيعمل حاجتين بس: يكتب/يحدّث صفوف الترجمة (Translation) للغة ar، وينضّف الكاش.
مش بيلمس أي بيانات ولا إعدادات ولا منطق تثبيت.
"""
import frappe

UI_STRINGS = {'Add attachment': 'إرفاق ملف', 'Additional Allowed MCP Roles': 'أدوار MCP الإضافية المسموحة', 'Agent Instructions': 'تعليمات الوكيل', 'All apps': 'كل التطبيقات', 'Allowed Doctypes for Guest Uploads': 'أنواع المستندات المسموح للزائر برفعها', 'A bill to a customer for what you sold.': 'فاتورة للعميل عن اللي بعته.', 'Background Task': 'مهمة في الخلفية', 'Background color': 'لون الخلفية', 'Backup Guide': 'دليل النسخ الاحتياطي', 'Breadcrumb': 'مسار التنقل', 'Classic': 'كلاسيكي', 'Clear Link': 'مسح الربط', 'Clear all filters': 'مسح كل الفلاتر', 'Clear the filters to see all records.': 'امسح الفلاتر عشان تشوف كل السجلات.', 'Collapse sidebar': 'طي القائمة الجانبية', 'Company Letterhead - Grey': 'ترويسة الشركة - رمادي', 'Connect MCP clients to': 'وصّل عملاء MCP بـ', 'Enable Combobox Fields (Beta)': 'تفعيل حقول القوائم المنسدلة (تجريبي)', 'Enable MCP': 'تفعيل MCP', 'Enable Snapshot Reports': 'تفعيل تقارير اللقطات', 'Flow': 'التدفق', 'Font size': 'حجم الخط', 'Geo': 'الموقع الجغرافي', 'Get Advances Received': 'جلب الدفعات المقدمة المستلمة', 'Integration Guide': 'دليل التكامل', 'Item': 'صنف', 'Last Edited By You': 'آخر تعديل بواسطتك', 'More Options': 'خيارات أكثر', 'No New Notifications': 'مفيش إشعارات جديدة', 'Not sent': 'لم تُرسل', 'Notification categories': 'أنواع الإشعارات', 'Quotation': 'عرض سعر', 'Search': 'بحث', 'Server Name': 'اسم السيرفر', 'Sidebar Menu': 'قائمة الشريط الجانبي', 'Snapshot Reports': 'تقارير اللقطات', 'Sort': 'ترتيب', 'Submission Queue Timeout': 'مهلة طابور الإرسال', 'Sync Timeout (Seconds)': 'مهلة المزامنة (ثانية)', 'Text color': 'لون النص', 'Text style': 'نمط النص', 'These roles can connect to MCP in addition to Desk User.': 'الأدوار دي تقدر تتصل بـMCP بالإضافة لمستخدم سطح المكتب.', 'Today': 'النهاردة', 'Update Auto Repeat Reference': 'تحديث مرجع التكرار التلقائي', 'Use Classic Charts': 'استخدم الرسوم الكلاسيكية', 'User': 'مستخدم', 'View Documentation': 'عرض التوثيق', 'You have no new notifications': 'مفيش إشعارات جديدة عندك', 'Company': 'الشركة', 'Access': 'الوصول', 'Paid To Account': 'الحساب المدفوع إليه', 'Paid From Account': 'الحساب المدفوع منه', 'Book Advance Payments in Separate Party Account': 'تسجيل الدفعات المقدمة في حساب منفصل للطرف', 'Account Head': 'رأس الحساب', 'Received Amount': 'المبلغ المستلم', 'Company Currency': 'بعملة الشركة', 'Paid Amount': 'المبلغ المدفوع', '(Company Currency)': '(بعملة الشركة)', 'Please fill the following mandatory fields before saving:': 'من فضلك كمّل الحقول المطلوبة دي قبل الحفظ:', 'In {0}, {1} is required in every row.': 'في {0}، {1} مطلوب في كل صف.', 'In {0}, {1} is required in every row': 'في {0}، {1} مطلوب في كل صف.', 'is required in row {0}': 'مطلوب في الصف {0}', 'Discount To': 'الخصم إلى', 'Try the new navigation': 'جرّب التنقل الجديد', 'Try it': 'جرّبه', 'Desktop Icons': 'أيقونات سطح المكتب', 'Rep Custody': 'عهدة المندوب', 'Shipping Company': 'شركة الشحن', 'Shipping Settings': 'إعدادات الشحن', 'Shipping Settlement': 'تسوية الشحن', 'Shipment Follow Up': 'متابعة الشحنات', 'Rep Custody On Hand': 'عهدة المندوب المتاحة', 'Shipping Settlement Summary': 'ملخص تسويات الشحن', 'Masters': 'البيانات الأساسية', 'Expense Claims (This Month)': 'مطالبات المصروفات (هذا الشهر)', 'Approved Claims (This Month)': 'مطالبات معتمدة (هذا الشهر)', 'Rejected Claims (This Month)': 'مطالبات مرفوضة (هذا الشهر)', 'Holiday List Assignment': 'إسناد قائمة الأجازات', 'Leave Setup': 'إعداد الإجازات', 'Employee CTC Break-up': 'تفصيل إجمالي تكلفة الموظف', 'Total Outgoing Salary(Last month)': 'إجمالي الرواتب المصروفة (الشهر الماضي)', 'Total Salary Structure': 'إجمالي هياكل الرواتب', 'Total Incentive Given(Last month)': 'إجمالي الحوافز الممنوحة (الشهر الماضي)', 'Hiring Pipeline': 'مسار التوظيف', 'Job Portal': 'بوابة الوظائف', 'Job Applicant Pipeline': 'مسار المتقدمين', 'Total Applicants (This month)': 'إجمالي المتقدمين (هذا الشهر)', 'Job Offers (This Month)': 'عروض العمل (هذا الشهر)', 'Employee Exits (This Year)': 'خروج الموظفين (هذا العام)', 'Promotions (This Month)': 'الترقيات (هذا الشهر)', 'Support issues opened each month.': 'مشاكل الدعم المفتوحة كل شهر.', 'Profiles': 'الملفات الشخصية', 'Your customers, ranked by what you deliver to them.': 'عملاؤك مرتبين حسب اللي بتوصله لهم.', 'Agents': 'الوكلاء', 'Flow Agent': 'وكيل التدفق', 'Flow Tool': 'أداة التدفق', 'Flow Trigger': 'مشغّل التدفق', 'Knowledge': 'المعرفة', 'Flow Knowledge Base': 'قاعدة معرفة التدفق', 'Flow Knowledge Source': 'مصدر معرفة التدفق', 'Conversations': 'المحادثات', 'Flow Session': 'جلسة تدفق', 'Flow Run': 'تشغيل تدفق', 'Flow Model': 'نموذج تدفق', 'Flow Provider': 'مزوّد تدفق', 'Flow Knowledge Settings': 'إعدادات معرفة التدفق', 'Flow Skill': 'مهارة تدفق', 'Complete Work Order Based On': 'أمر العمل مكتمل بناءً على', 'No dashboard named Home': 'مفيش لوحة تحكم اسمها الرئيسية', 'Check the link, or open one from the dashboard list.': 'اتأكد من اللينك، أو افتح لوحة من قائمة اللوحات.', 'Dashboard List': 'قائمة لوحات التحكم', '1 filter applied': 'فلتر واحد مطبّق', 'A company or person you buy goods or services from.': 'شركة أو شخص بتشتري منه سلع أو خدمات.', 'A company or person you sell goods or services to.': 'شركة أو شخص بتبيع له سلع أو خدمات.', "A customer's confirmed order.": 'أمر مؤكد من العميل.', 'A direct entry in your books, for anything without its own form.': 'قيد مباشر في دفاترك لأي حاجة ملهاش شاشة خاصة.', 'A legal entity with its own books, like your business or a subsidiary.': 'كيان قانوني له دفاتره، زي شركتك أو شركة تابعة.', 'A product or service you buy, sell or keep in stock.': 'منتج أو خدمة بتشتريها أو بتبيعها أو بتحتفظ بها في المخزون.', 'Accounts and Transaction Details': 'الحسابات وتفاصيل الحركات', 'Africa/Cairo': 'أفريقيا/القاهرة', 'An order you place with a supplier.': 'أمر بتعمله مع مورد.', 'Appraisal Overview': 'نظرة عامة على التقييم', 'Appraisals (This Year)': 'التقييمات (هذا العام)', 'Asset': 'أصل', 'Attendance': 'الحضور', 'Background Job Activity': 'نشاط المهام في الخلفية', 'Benefit Claims': 'مطالبات المزايا', 'Benefit Claims (This Month)': 'مطالبات المزايا (هذا الشهر)', 'Claims by Type': 'المطالبات حسب النوع', 'Completed Projects': 'مشاريع مكتملة', 'Department Wise Employee Count': 'عدد الموظفين حسب الإدارة', 'Department wise Expense Claims': 'مطالبات المصروفات حسب الإدارة', 'Document Naming': 'تسمية المستندات', 'EasyOrders Product Taager Code': 'كود التاجر للمنتج في إيزي أوردرز', 'EasyOrders SKU': 'كود SKU في إيزي أوردرز', 'EasyOrders Status': 'حالة إيزي أوردرز', 'EasyOrders Variant Taager Code': 'كود التاجر للمتغير في إيزي أوردرز', 'Email Activity': 'نشاط البريد', 'Employees by Age': 'الموظفون حسب السن', 'Employment': 'العمل والوظيفة', 'Expense Claims': 'مطالبات المصروفات', 'Goals In Progress': 'أهداف قيد التنفيذ', 'Guest': 'زائر', 'Hiring vs Attrition Count': 'التعيينات مقابل الاستقالات', 'How far along your open projects are.': 'مشاريعك المفتوحة وصلت لفين.', 'How many inspections you run each month.': 'كام فحص بتعمله كل شهر.', 'Human Resource': 'الموارد البشرية', 'Issues Opened': 'المشاكل المفتوحة', 'Leave Applications by Type': 'طلبات الإجازة حسب النوع', 'Login': 'تسجيل الدخول', 'Login Activity': 'نشاط الدخول', 'Max Bulk Print Documents': 'أقصى عدد مستندات للطباعة المجمّعة', 'Max Concurrent Bulk Exports Per User': 'أقصى عدد تصدير مجمّع متزامن للمستخدم', 'Maximum number of documents that can be combined into a single bulk PDF export.': 'أقصى عدد مستندات ممكن تتجمع في ملف PDF واحد.', 'Money you received or paid, matched against invoices.': 'فلوس استلمتها أو دفعتها ومربوطة بالفواتير.', 'Moves, receives, issues or manufactures stock.': 'حركة أو استلام أو صرف أو تصنيع للمخزون.', 'New leads coming in each week.': 'عملاء محتملون جدد كل أسبوع.', 'No': 'لا', 'No data yet': 'مفيش بيانات لسه', 'Notifications By Type': 'الإشعارات حسب النوع', 'Ongoing Appraisal Cycles': 'دورات تقييم جارية', 'Open Non Conformances': 'حالات عدم مطابقة مفتوحة', 'Open Quality Actions': 'إجراءات جودة مفتوحة', 'Open Quality Reviews': 'مراجعات جودة مفتوحة', 'Print the PDF': 'اطبع الـPDF', 'Profit and Loss': 'الأرباح والخسائر', 'Project': 'مشروع', 'Quality Inspections': 'فحوصات الجودة', 'Resolved Issues': 'مشاكل تم حلها', 'Sales orders still waiting to be delivered or billed.': 'أوامر بيع مستنية التسليم أو الفوترة.', 'Shift and Attendance': 'الورديات والحضور', 'Show Organizational Chart to All Employees': 'إظهار الهيكل التنظيمي لكل الموظفين', 'Stock Value by Item Group': 'قيمة المخزون حسب مجموعة الأصناف', 'Subcontracting Order': 'أمر تصنيع لدى الغير', 'System User': 'مستخدم نظام', 'Tax Exemption Proofs (This Year)': 'إثباتات الإعفاء الضريبي (هذا العام)', 'Timesheet Activity Breakup': 'تفصيل نشاط الجدول الزمني', 'Total Employees': 'إجمالي الموظفين', 'Update Rate and Availability': 'تحديث السعر والتوافر', 'Webpage Views': 'مشاهدات الصفحات', 'Website User': 'مستخدم موقع', 'What your assets are worth, year by year.': 'قيمة أصولك سنة بسنة.', 'When unchecked, only users who can read all employees, such as HR, see the chart': 'لو مش مفعّل، بس اللي يقدر يقرأ كل الموظفين (زي HR) بيشوف المخطط', 'Where your purchase orders stand: to receive, to bill, or done.': 'أوامر الشراء وصلت لفين: للاستلام، للفوترة، أو خلصت.', 'Your work orders by status, from planned to completed.': 'أوامر العمل حسب الحالة من التخطيط للإنهاء.', 'and 1 more': 'وواحد كمان', 'wkhtmltopdf is deprecated and will be removed in version 17.': 'wkhtmltopdf قديم وهيتشال في الإصدار 17.', 'AI Agents': 'وكلاء الذكاء الاصطناعي', 'Payments': 'المدفوعات', 'Payroll': 'الرواتب', 'Recruitment': 'التوظيف', 'Selling': 'المبيعات', 'Stock': 'المخزون', 'Buying': 'المشتريات', 'Manufacturing': 'التصنيع', 'HR Setup': 'الموارد البشرية', 'Quality': 'الجودة', 'Projects': 'المشاريع', 'Assets': 'الأصول', 'Accounting': 'المحاسبة', 'Tools': 'أدوات', 'System': 'إعدادات النظام', 'Shift & Attendance': 'الورديات', 'Expenses': 'المصروفات', 'Leaves': 'الإجازات', 'Performance': 'الأداء', 'Tax & Benefits': 'الضرائب والمزايا', 'Support': 'الدعم', 'Users': 'المستخدمون', 'Website': 'الموقع الإلكتروني', 'Integrations': 'التكاملات', 'Financial Reports': 'التقارير المالية', 'Invoicing': 'الفوترة', 'CRM': 'إدارة العملاء', 'Sales Invoiced': 'فواتير المبيعات', 'Payments Received': 'الدفعات المستلمة', 'Purchases Billed': 'المشتريات المفوترة', 'Payments Made': 'الدفعات المصروفة', 'Orders to Deliver': 'أوامر بانتظار التسليم', 'Orders to Bill': 'أوامر بانتظار الفوترة', 'Purchases to Receive': 'مشتريات بانتظار الاستلام', 'Purchases to Bill': 'مشتريات بانتظار الفوترة', 'Overdue Sales Invoices': 'فواتير مبيعات متأخرة', 'Open ToDos': 'مهام مفتوحة', 'Failed Scheduled Jobs': 'وظائف مجدولة فاشلة', 'Total Outstanding Amount': 'إجمالي المبلغ المستحق', 'Total Stock Value': 'إجمالي قيمة المخزون', 'Customers': 'العملاء', 'Suppliers': 'الموردون', 'Active Customers': 'عملاء نشطون', 'Active Suppliers': 'موردون نشطون', 'Total Active Items': 'إجمالي الأصناف النشطة', "Your income and expenses over the year, and what's left as profit.": 'إيراداتك ومصروفاتك على مدار السنة، والمتبقي كربح.', 'New Payment Entry': 'قيد دفع جديد', 'Invite your team': 'ادعُ فريقك', 'Add User': 'إضافة مستخدم', 'Income': 'الإيرادات', 'New {0}': '{0} جديد', 'New Journal Entry': 'قيد يومية جديد', 'New Customer': 'عميل جديد', 'New Item': 'صنف جديد', 'View List': 'عرض القائمة', 'Load more': 'المزيد', 'Annual Sales': 'المبيعات السنوية', 'Annual Purchase': 'المشتريات السنوية', 'Total Sales Amount': 'إجمالي المبيعات', 'Total Purchase Amount': 'إجمالي المشتريات', 'Total Incoming Bills': 'إجمالي فواتير الشراء', 'Total Outgoing Bills': 'إجمالي فواتير البيع', 'Total Incoming Payment': 'إجمالي الدفعات الواردة', 'Total Outgoing Payment': 'إجمالي الدفعات الصادرة', 'Total Warehouses': 'عدد المخازن', 'Total Assets': 'إجمالي الأصول', 'Asset Value': 'قيمة الأصول', 'New Assets (This Year)': 'أصول جديدة (هذا العام)', 'Total System Users': 'إجمالي مستخدمي النظام', 'Total Website Users': 'إجمالي مستخدمي الموقع', 'Website Themes': 'قوالب الموقع', 'Published Web Pages': 'صفحات منشورة', 'Published Web Forms': 'نماذج منشورة', 'Error Logs': 'سجلات الأخطاء', 'Scheduled Jobs': 'الوظائف المجدولة', 'Active RQ Worker': 'عامل RQ نشط', 'Purchase Orders Count': 'عدد أوامر الشراء', 'Sales Orders Count': 'عدد أوامر البيع', 'Purchase Orders to Bill': 'أوامر شراء بانتظار الفوترة', 'Purchase Orders to Receive': 'أوامر شراء بانتظار الاستلام', 'Sales Orders to Bill': 'أوامر بيع بانتظار الفوترة', 'Sales Orders to Deliver': 'أوامر بيع بانتظار التسليم', 'Open Work Orders': 'أوامر عمل مفتوحة', 'Open Projects': 'مشاريع مفتوحة', 'Open Issues': 'مشاكل مفتوحة', 'Overdue Issues': 'مشاكل متأخرة', 'Non Completed Tasks': 'مهام غير مكتملة', 'Active Employees': 'موظفون نشطون', 'Employees Joining (This Quarter)': 'موظفون يلتحقون (هذا الربع)', 'Employees Relieving (This Quarter)': 'موظفون يتركون العمل (هذا الربع)', 'New Hires (This Year)': 'تعيينات جديدة (هذا العام)', 'Job Openings': 'وظائف شاغرة', 'Total Applicants (This Month)': 'إجمالي المتقدمين (هذا الشهر)', 'Timesheet Working Hours': 'ساعات العمل المسجلة', 'Holidays in this month': 'أجازات هذا الشهر', 'Number of Employees on Leave (Today)': 'الموظفون في أجازة (النهاردة)', 'Number of Employees on Leave (This Month)': 'الموظفون في أجازة (هذا الشهر)', 'Total Present (This Month)': 'الحضور (هذا الشهر)', 'Total Absent (This Month)': 'الغياب (هذا الشهر)', 'Monthly Completed Work Orders': 'أوامر عمل مكتملة (شهريًا)', 'Monthly Total Work Orders': 'إجمالي أوامر العمل (شهريًا)', 'Manufactured Items Value': 'قيمة الأصناف المصنّعة'}


UI_STRINGS.update({
    "API Base URL": "عنوان الـ API",
    "API Base URL (testing)": "عنوان الـ API (اختبار)",
    "Accounting Extras Settings": "إعدادات المحاسبة الإضافية",
    "Activity Code": "كود النشاط",
    "Administrator": "مدير النظام",
    "Allow Negative Stock": "السماح بمخزون سالب",
    "Attempts": "المحاولات",
    "Automatic Cancel / Refund": "الإلغاء والاسترجاع التلقائي",
    "Backup Settings": "إعدادات النسخ الاحتياطي",
    "Branch ID": "رقم الفرع",
    "By weight": "حسب الوزن",
    "Cash on Delivery": "الدفع عند الاستلام",
    "Cheque": "شيك",
    "Cheque Balances": "أرصدة الشيكات",
    "Cheque Log": "سجل الشيكات",
    "Cheque Reference": "مرجع الشيك",
    "Cheques Due Soon": "شيكات مستحقة قريبًا",
    "Collected": "محصّل",
    "Create Missing Customers": "إنشاء العملاء الناقصين",
    "Create Missing Items (not recommended)": "إنشاء الأصناف الناقصة (غير مستحسن)",
    "Created By": "أنشأه",
    "Created On": "تاريخ الإنشاء",
    "Customer Phone": "تليفون العميل",
    "Daily Sync Hour": "ساعة المزامنة اليومية",
    "Database Restore": "استرجاع النسخ الاحتياطية",
    "Delivery Lead Days": "أيام التوصيل",
    "EO Bridge Settings": "إعدادات إيزي أوردرز",
    "EO Order Link": "أوردرات إيزي أوردرز",
    "EO Payment Map": "ربط طرق الدفع",
    "EO Stock Sync Item": "ربط أصناف المخزون",
    "EO Stock Sync Log": "سجل مزامنة المخزون",
    "EO Webhook Event": "أحداث الـ webhook",
    "ERPNext Defaults": "الافتراضيات في ERPNext",
    "ERPNext Documents": "مستندات ERPNext",
    "ETA Settings": "إعدادات الفاتورة الإلكترونية",
    "ETA Submission Log": "سجل الإرسال للمصلحة",
    "ETA Tax Map": "خريطة الضرائب",
    "EasyOrders": "إيزي أوردرز",
    "EasyOrders API Key (read)": "مفتاح الـ API بتاع إيزي أوردرز (قراءة)",
    "EasyOrders Code": "كود إيزي أوردرز",
    "EasyOrders Item Map": "ربط أصناف إيزي أوردرز",
    "EasyOrders Log": "سجل إيزي أوردرز",
    "EasyOrders Order": "أوردر إيزي أوردرز",
    "EasyOrders Order ID": "رقم الأوردر في إيزي أوردرز",
    "EasyOrders Payment Method": "طريقة الدفع في إيزي أوردرز",
    "EasyOrders Product ID": "رقم الصنف في إيزي أوردرز",
    "EasyOrders Settings": "إعدادات إيزي أوردرز",
    "EasyOrders Shipping": "الشحن في إيزي أوردرز",
    "EasyOrders Store ID": "رقم المتجر في إيزي أوردرز",
    "EasyOrders Total": "الإجمالي في إيزي أوردرز",
    "EasyOrders Variant ID": "رقم المتغير في إيزي أوردرز",
    "Endpoint": "نقطة الاتصال",
    "Event Key": "مفتاح الحدث",
    "Failed Attempts": "محاولات فاشلة",
    "Flat per shipment": "مبلغ ثابت لكل شحنة",
    "Good afternoon": "مساء الخير",
    "Good afternoon, {0}": "مساء الخير، {0}",
    "Good evening": "مساء الخير",
    "Good evening, {0}": "مساء الخير، {0}",
    "Good morning": "صباح الخير",
    "Good morning, {0}": "صباح الخير، {0}",
    "HTTP Status": "حالة الـ HTTP",
    "Idempotency-Key": "مفتاح منع التكرار",
    "Identity URL": "عنوان الهوية",
    "In transit": "في الطريق",
    "Inbound": "وارد",
    "Internal ID": "المعرّف الداخلي",
    "Last Attempt": "آخر محاولة",
    "Last Attempt At": "وقت آخر محاولة",
    "Last Edited By": "آخر تعديل بواسطة",
    "Last Edited On": "آخر تعديل في",
    "Last Error": "آخر خطأ",
    "Last Event At": "وقت آخر حدث",
    "Last Failure Reason": "سبب آخر فشل",
    "Last Push": "آخر إرسال",
    "Last Pushed Qty": "آخر كمية مُرسلة",
    "Last Status": "آخر حالة",
    "Last Successful Sync": "آخر مزامنة ناجحة",
    "Last Synced At": "وقت آخر مزامنة",
    "Last Updated On": "آخر تحديث",
    "Linked DocType": "نوع المستند المرتبط",
    "Linked Document": "المستند المرتبط",
    "Long ID": "المعرّف الطويل",
    "Max Pushes per Run": "أقصى عدد إرسالات في المرة",
    "Max Retries": "أقصى عدد محاولات",
    "Modes": "الأنماط",
    "Modified By": "عدّله",
    "Modified On": "تاريخ التعديل",
    "Needs Review": "محتاج مراجعة",
    "New Status": "الحالة الجديدة",
    "Next Retry At": "وقت المحاولة القادمة",
    "Old Status": "الحالة القديمة",
    "Outbound": "صادر",
    "Owner": "المالك",
    "Partner": "شريك",
    "Partner Equity": "حقوق الشريك",
    "Payload": "البيانات المُرسلة",
    "Payload Hash": "بصمة البيانات",
    "Payload Retention (days)": "مدة الاحتفاظ بالبيانات (أيام)",
    "Payment Method Map": "ربط طرق الدفع",
    "Pending Idempotency Key": "مفتاح منع التكرار المعلّق",
    "Percent of invoice value": "نسبة من قيمة الفاتورة",
    "Processed At": "وقت المعالجة",
    "Product Taager Code": "كود المنتج عند تاجر",
    "Profit Distribution": "توزيع الأرباح",
    "Profit Share": "حصة الشريك",
    "Push Stock Quantities to EasyOrders": "إرسال كميات المخزون لإيزي أوردرز",
    "Pushed At": "وقت الإرسال",
    "Pushed Qty": "الكمية المُرسلة",
    "Quarantine Reason": "سبب الحجز",
    "Raw Payload": "البيانات الخام",
    "Receive": "استلام",
    "Received At": "وقت الاستلام",
    "Reconcile Open Orders Daily": "مطابقة الأوردرات المفتوحة يوميًا",
    "Rep Custody Item": "صنف عهدة المندوب",
    "Request": "الطلب",
    "Review Reason": "سبب المراجعة",
    "Sales Order Submit Mode": "طريقة ترحيل أمر البيع",
    "Sales Team": "فريق البيع",
    "Sandbox": "بيئة الاختبار",
    "Secret Verified": "السر متأكد",
    "Shipment": "الشحنة",
    "Shipping Custody": "الشحن والعهد",
    "Shipping Item": "صنف الشحن",
    "Shipping Settlement Line": "بند تسوية الشحن",
    "Stock Sync (ERPNext to EasyOrders)": "مزامنة المخزون (من ERPNext لإيزي أوردرز)",
    "Store ID": "رقم المتجر",
    "Submission UUID": "معرّف الإرسال (UUID)",
    "Sync Interval (minutes)": "فاصل المزامنة (دقائق)",
    "Sync Mode": "نمط المزامنة",
    "Sync Status": "حالة المزامنة",
    "The EasyOrders API allows 40 requests per minute per key.": "واجهة إيزي أوردرز بتسمح بـ 40 طلب في الدقيقة لكل مفتاح.",
    "Under Collection": "تحت التحصيل",
    "Variant Taager Code": "كود المتغير عند تاجر",
    "Webhook Secret - New Orders": "سر الـ webhook — الأوردرات الجديدة",
    "Webhook Secret - Order Status": "سر الـ webhook — حالة الأوردر",
    "order-status-update": "تحديث حالة الأوردر",
    "{0} of {1} done · {2} skipped": "تم {0} من {1} · واتخطى {2}",
    "{0} of {1} steps done": "تم {0} من {1} خطوة",
})


def run(pw=None):
    out = {"language": "ar", "seen": len(UI_STRINGS), "created": 0, "updated": 0, "errors": []}
    if not frappe.db.exists("Language", "ar"):
        out["errors"].append("language ar missing")
        return out
    for src_text, ar_text in UI_STRINGS.items():
        try:
            name = frappe.db.get_value("Translation",
                                       {"language": "ar", "source_text": src_text}, "name")
            if name:
                if frappe.db.get_value("Translation", name, "translated_text") != ar_text:
                    frappe.db.set_value("Translation", name, "translated_text", ar_text,
                                        update_modified=False)
                    out["updated"] += 1
            else:
                doc = frappe.get_doc({
                    "doctype": "Translation",
                    "language": "ar",
                    "source_text": src_text,
                    "translated_text": ar_text,
                })
                doc.insert(ignore_permissions=True)
                out["created"] += 1
        except Exception as e:
            out["errors"].append("%s: %s" % (src_text[:40], str(e)[:120]))
    frappe.db.commit()
    frappe.clear_cache()
    out["total_ar_rows"] = frappe.db.count("Translation", {"language": "ar"})
    print(out)
    return out
