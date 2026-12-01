# CA#1 — Verification of a 16-Tap FIR Filter Using Cocotb

## Description

In this assignment, you are provided with the Verilog/SystemVerilog RTL implementation of a Finite Impulse Response (FIR) filter (`FIRfilter.sv`). Your task is to develop a Python-based testbench using **Cocotb** to verify the functionality of the provided hardware.

You must understand the module interface, generate input stimuli, model the external input and output memories in Python, and automatically check the results produced by the RTL. The objective is to verify the supplied design, not to redesign it.

---

## FIR Filter Operation

An FIR filter calculates each output sample as a weighted sum of the current input sample and previous input samples. This implementation uses **16 coefficients (16 taps)**.

![Figure 1. FIR Filter Datapath](images/fir_datapath.png)

*Figure 1. FIR Filter Datapath*

$$y[n] = \sum_{k=0}^{15} h[k] \times x[n-k]$$

Here, `x[n]` is the current input sample, `y[n]` is the output sample, and `h[k]` is the coefficient at index `k`. For the first output samples, input samples before the beginning of the input sequence are treated as zero (zero initial history).

The coefficients are stored in the RTL lookup table (LUT):

| Address `k` | `h[k]` | Address `k` | `h[k]` |
| :---: | :---: | :---: | :---: |
| **0** | 0 | **8** | 1 |
| **1** | 0 | **9** | -1 |
| **2** | 1 | **10** | -2 |
| **3** | 1 | **11** | -3 |
| **4** | 2 | **12** | -3 |
| **5** | 2 | **13** | -1 |
| **6** | 3 | **14** | 1 |
| **7** | 2 | **15** | 4 |

The datapath uses signed 16-bit samples and coefficients. The multiplier output is 16 bits, so each product is truncated to its lower 16 bits before it is added to the accumulator. The accumulator is also 16 bits and wraps modulo $2^{16}$ after each addition. Your Python reference model must reproduce these operations and interpret each 16-bit bit pattern as a signed two's-complement value.

---

## Tasks

### Part 1 — Cocotb Testbench Setup

Create a Cocotb simulation environment for the supplied `FIRFilter` RTL. Your testbench must:

- Generate the clock signal using Cocotb.
- Apply and release reset correctly.
- Create and initialize a 16-location input memory in Python.
- Implement the input-memory read behavior: respond to `readMem` and `xAddress` by driving `xBus` with the selected sample.
- Create a 16-location output memory in Python and capture writes when `writeMem` is asserted.
- Apply the `start` request and monitor the `done` signal.

### Part 2 — Independent Python Reference Model

Implement a Python function that calculates the expected output samples from the input sequence and the coefficient table. This model must be independent of the RTL implementation.

- Use the FIR equation in the **FIR Filter Operation** section.
- Assume zero-valued samples before the beginning of the input sequence.

### Part 3 — Functional Verification

Develop tests for at least the following input patterns:

- Constant samples.
- Positive and negative samples.
- Random input samples. Use a fixed random seed so that a failing test can be reproduced.

### Part 4 — Automated Checking

Your testbench must determine pass or fail automatically. For every functional test:

- Calculate the expected output samples using your Python reference model.
- Collect the actual output samples through the Python output-memory model.
- Compare the expected and actual sequences, including the number of samples and their order.
- Use Cocotb assertions (for example, `assert` or `assertEqual`) so that a mismatch causes the test to fail.
- Print a concise test summary identifying the test name, number of samples checked, and pass/fail status.
- Printing values is not sufficient. A test that displays output values without automatically comparing them against independently calculated expected values does not satisfy this requirement.

### Part 5 — Clear and Informative Results

Your simulation output and report must include:

- A readable memory-transaction log showing input-memory reads (cycle or time, `xAddress`, and sample value) and output-memory writes (cycle or time, `yAddress`, and `Result`).
- A summary table for each test pattern showing the number of output samples, the number of matches, and the test status.
- At least one Python-generated plot comparing expected and actual output samples for a selected test. Plot them against sample index and include a legend and axis labels.
- A brief explanation of what the visualization demonstrates. For a correct run, expected and actual output traces should agree; if a mismatch occurs, the plot should make it easy to locate the affected sample.
- You may use Python libraries such as `matplotlib` for plotting. The plots should be generated from data collected by your Cocotb testbench, not drawn manually. You may also include a waveform screenshot for a selected transaction or control sequence.

---

## Notes

- You may organize your Cocotb testbench into multiple Python modules and test functions.
- You are encouraged to use reusable functions for clock generation, reset, memory initialization, and output checking.
- All functional checks must be performed automatically using Cocotb.
- Your tests should be designed to detect incorrect behavior rather than simply demonstrate successful execution.

---

## Deliverables

- A complete report containing answers to all parts of each question, written in **IEEE format in English**. Your report should include enough design illustration, description, actual data, and output justification. Note that your reports should be well organized.
- All Verilog codes, Python testbench, `Makefile`, and the produced result files (if there are any).

> **Attention:**
> Make a PDF file of your report and submit it to the course site. Also, compress all files and documents mentioned in the **Deliverables** section into a `.zip` file and upload the generated file.
> - Zip file name format: `YourFirstName-YourLastName-CA`
> - Email subject (exact phrase): `Submitting CA#1`

---

<div dir="rtl">

# ترجمه فارسی — تمرین کامپیوتری شماره ۱ (CA#1): راستی‌آزمایی فیلتر FIR ۱۶ تپی با استفاده از Cocotb

## شرح پروژه (Description)

در این تمرین، پیاده‌سازی RTL به زبان Verilog/SystemVerilog برای یک فیلتر **پاسخ ضربه محدود (FIR)** (`FIRfilter.sv`) در اختیار شما قرار گرفته است. وظیفه شما توسعه یک تست‌بنچ مبتنی بر پایتون با استفاده از **Cocotb** جهت راستی‌آزمایی عملکرد سخت‌افزار ارائه‌شده است.

شما باید رابط ماژول (Module Interface) را درک کنید، محرک‌های ورودی (Input Stimuli) را تولید کنید، حافظه‌های خارجی ورودی و خروجی را در پایتون مدل‌سازی نمایید و نتایج تولیدشده توسط RTL را به‌صورت خودکار بررسی کنید. هدف از این پروژه، راستی‌آزمایی طراحی ارائه‌شده است، نه بازطراحی آن.

---

## عملکرد فیلتر FIR

یک فیلتر FIR هر نمونه خروجی را به‌عنوان مجموع وزن‌دار نمونه ورودی فعلی و نمونه‌های ورودی قبلی محاسبه می‌کند. این پیاده‌سازی از **۱۶ ضریب (۱۶ تپ / 16 taps)** استفاده می‌کند.

</div>

![شکل ۱. مسیر داده فیلتر FIR](images/fir_datapath.png)

<div dir="rtl">

*شکل ۱. مسیر داده (Datapath) فیلتر FIR*

</div>

$$y[n] = \sum_{k=0}^{15} h[k] \times x[n-k]$$

<div dir="rtl">

در این رابطه، `x[n]` نمونه ورودی فعلی، `y[n]` نمونه خروجی و `h[k]` ضریب در اندیس `k` است. برای اولین نمونه‌های خروجی، نمونه‌های ورودی پیش از شروع دنباله ورودی برابر با صفر در نظر گرفته می‌شوند (تاریخچه اولیه صفر).

ضرایب در جدول جستجوی RTL (LUT) ذخیره شده‌اند:

</div>

| آدرس `k` | `h[k]` | آدرس `k` | `h[k]` |
| :---: | :---: | :---: | :---: |
| **0** | 0 | **8** | 1 |
| **1** | 0 | **9** | -1 |
| **2** | 1 | **10** | -2 |
| **3** | 1 | **11** | -3 |
| **4** | 2 | **12** | -3 |
| **5** | 2 | **13** | -1 |
| **6** | 3 | **14** | 1 |
| **7** | 2 | **15** | 4 |

<div dir="rtl">

مسیر داده از نمونه‌ها و ضرایب ۱۶ بیتی علامت‌دار (Signed) استفاده می‌کند. خروجی ضرب‌کننده ۱۶ بیتی است؛ بنابراین هر حاصل‌ضرب پیش از جمع شدن با انباشتگر (Accumulator)، به ۱۶ بیت پایینی خود برش داده (Truncated) می‌شود. انباشتگر نیز ۱۶ بیتی است و پس از هر جمع به پیمانه $2^{16}$ سرریز و چرخش (Wrap) می‌کند. مدل مرجع پایتون شما باید همین عملیات را بازتولید کرده و هر الگوی ۱۶ بیتی را به‌عنوان یک مقدار علامت‌دار مکمل دو (Two's-complement) تفسیر کند.

---

## بخش‌های پروژه (Tasks)

### بخش ۱ — راه‌اندازی تست‌بنچ Cocotb

یک محیط شبیه‌سازی Cocotb برای RTL ارائه‌شده (`FIRFilter`) ایجاد کنید. تست‌بنچ شما باید موارد زیر را انجام دهد:

- تولید سیگنال کلاک با استفاده از Cocotb.
- اعمال و آزادسازی صحیح سیگنال ریست (`reset`).
- ایجاد و مقداردهی اولیه یک حافظه ورودی ۱۶ خانه‌ای در پایتون.
- پیاده‌سازی رفتار خواندن از حافظه ورودی: پاسخ به سیگنال‌های `readMem` و `xAddress` با قرار دادن نمونه انتخاب‌شده روی گذرگاه `xBus`.
- ایجاد یک حافظه خروجی ۱۶ خانه‌ای در پایتون و ثبت نوشتن‌ها هنگام فعال بودن سیگنال `writeMem`.
- اعمال درخواست شروع (`start`) و پایش سیگنال اتمام (`done`).

### بخش ۲ — مدل مرجع مستقل در پایتون

تابعی در پایتون پیاده‌سازی کنید که نمونه‌های خروجی مورد انتظار را از روی دنباله ورودی و جدول ضرایب محاسبه کند. این مدل باید کاملاً مستقل از پیاده‌سازی RTL باشد.

- از معادله FIR موجود در بخش **عملکرد فیلتر FIR** استفاده کنید.
- نمونه‌های پیش از آغاز دنباله ورودی را برابر صفر فرض کنید.

### بخش ۳ — راستی‌آزمایی عملکردی (Functional Verification)

تست‌هایی را حداقل برای الگوهای ورودی زیر توسعه دهید:

- نمونه‌های ثابت (Constant samples).
- نمونه‌های مثبت و منفی.
- نمونه‌های ورودی تصادفی. از یک seed تصادفی ثابت استفاده کنید تا در صورت شکست تست، امکان بازتولید آن وجود داشته باشد.

### بخش ۴ — بررسی خودکار (Automated Checking)

تست‌بنچ شما باید قبولی (Pass) یا ردی (Fail) را به‌صورت خودکار تشخیص دهد. برای هر تست عملکردی:

- نمونه‌های خروجی مورد انتظار را با استفاده از مدل مرجع پایتون محاسبه کنید.
- نمونه‌های خروجی واقعی را از طریق مدل حافظه خروجی در پایتون جمع‌آوری کنید.
- دنباله‌های مورد انتظار و واقعی را، شامل تعداد نمونه‌ها و ترتیب آن‌ها، با یکدیگر مقایسه کنید.
- از assertionهای Cocotb (برای مثال `assert` یا `assertEqual`) استفاده کنید تا در صورت عدم تطابق، تست با شکست مواجه شود.
- یک خلاصه تست مختصر و مفید چاپ کنید که نام تست، تعداد نمونه‌های بررسی‌شده و وضعیت Pass/Fail را مشخص کند.
- صرفاً چاپ کردن مقادیر کافی نیست. تستی که مقادیر خروجی را بدون مقایسه خودکار با مقادیر مورد انتظارِ محاسبه‌شده به‌صورت مستقل نمایش دهد، این نیازمندی را برآورده نمی‌کند.

### بخش ۵ — نتایج شفاف و آموزنده

خروجی شبیه‌سازی و گزارش شما باید شامل موارد زیر باشد:

- یک لاگ خوانا از تراکنش‌های حافظه که خواندن‌های حافظه ورودی (سیکل یا زمان، `xAddress` و مقدار نمونه) و نوشتن‌های حافظه خروجی (سیکل یا زمان، `yAddress` و `Result`) را نشان دهد.
- یک جدول خلاصه برای هر الگوی تست که تعداد نمونه‌های خروجی، تعداد تطابق‌ها و وضعیت تست را نمایش دهد.
- حداقل یک نمودار تولیدشده با پایتون که نمونه‌های خروجی مورد انتظار و واقعی را برای یک تست منتخب با هم مقایسه کند. آن‌ها را بر حسب اندیس نمونه رسم کرده و راهنمای نمودار (Legend) و برچسب محورها (Axis Labels) را لحاظ کنید.
- توضیحی مختصر درباره آنچه تصویرسازی نشان می‌دهد. برای یک اجرای صحیح، منحنی‌های خروجی مورد انتظار و واقعی باید بر هم منطبق باشند؛ و در صورت بروز عدم تطابق، نمودار باید یافتن نمونه آسیب‌دیده را آسان کند.
- می‌توانید از کتابخانه‌های پایتون مانند `matplotlib` برای رسم نمودار استفاده کنید. نمودارها باید از روی داده‌های جمع‌آوری‌شده توسط تست‌بنچ Cocotb تولید شوند و نباید به‌صورت دستی رسم گردند. همچنین می‌توانید اسکرین‌شات شکل‌موج (Waveform) را برای یک تراکنش یا دنباله کنترلی منتخب در گزارش قرار دهید.

---

## نکات (Notes)

- می‌توانید تست‌بنچ Cocotb خود را در چند ماژول پایتون و چند تابع تست سازمان‌دهی کنید.
- توصیه می‌شود از توابع قابل استفاده مجدد برای تولید کلاک، ریست، مقداردهی اولیه حافظه و بررسی خروجی استفاده کنید.
- تمام بررسی‌های عملکردی باید به‌صورت خودکار و با استفاده از Cocotb انجام شوند.
- تست‌های شما باید به‌گونه‌ای طراحی شوند که رفتار نادرست را کشف کنند، نه اینکه صرفاً اجرای موفق را نمایش دهند.

---

## موارد تحویلی (Deliverables)

- یک گزارش کامل شامل پاسخ تمامی بخش‌های هر سؤال که باید **به زبان انگلیسی و در قالب IEEE** نوشته شود. گزارش شما باید شامل تصویرسازی، توضیحات، داده‌های واقعی و توجیه خروجی‌ها به اندازه کافی باشد. توجه داشته باشید که گزارش باید به‌خوبی سازمان‌دهی شده باشد.
- تمامی کدهای Verilog، تست‌بنچ پایتون، فایل `Makefile` و فایل‌های نتایج تولیدشده (در صورت وجود).

> **توجه:**
> از گزارش خود یک فایل PDF تهیه کرده و در سایت درس بارگذاری کنید. همچنین، تمام فایل‌ها و مستندات ذکرشده در بخش **موارد تحویلی** را در یک فایل `.zip` فشرده کرده و فایل تولیدشده را آپلود نمایید.
> - فرمت نام فایل زیپ: `YourFirstName-YourLastName-CA`
> - موضوع ایمیل (دقیقاً همین عبارت): `Submitting CA#1`

</div>
