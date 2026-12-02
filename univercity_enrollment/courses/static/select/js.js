function searchCourse() {
    const courseCode = document.getElementById('courseCodeInput').value.trim();
    if (!courseCode) {
        alert('لطفاً کد درس را وارد کنید.');
        return;
    }

    fetch(`/courses/search/?code=${encodeURIComponent(courseCode)}`, {
        headers: {
            'Accept': 'application/json',
        }

    })
    .then(response => {
        if (!response.ok) {
            throw new Error('خطا در ارتباط با سرور kdjs');
        }
        return response.json();
    })
    .then(data => {
        console.log('پاسخ سرور:', data);

        const courseList = document.getElementById('courseList');
        courseList.innerHTML = '';

        if (data.error) {
            alert(data.error);
            return;
        }

        if (!data.courses || data.courses.length === 0) {
            alert('هیچ درسی یافت نشد.');
            return;
        }

        // نمایش لیست درس‌ها
        data.courses.forEach(course => {
            const courseRow = document.createElement('div');
            courseRow.className = 'course-row';
            courseRow.innerHTML = `
                <div class="course-info">
                    <p><strong>نام درس:</strong> ${course.name || 'نامشخص'}</p>
                    <p><strong>کد درس:</strong> ${course.code || 'نامشخص'}</p>
                    <p><strong>واحدها:</strong> ${course.units || 'نامشخص'}</p>
                    <p><strong>استاد:</strong> ${course.professor || 'نامشخص'}</p>
                    <p><strong>زمان:</strong> ${course.schedule || 'نامشخص'}</p>
                    <p><strong>مکان:</strong> ${course.location || 'نامشخص'}</p>
                    <p><strong>ظرفیت:</strong> ${course.zarfiat || 'نامشخص'}</p>
                    <p><strong>شهریه متغیر:</strong> ${course.fees ? course.fees.toLocaleString() + ' تومان' : 'نامشخص'}</p>
                </div>
                <button class="select-btn" data-id="${course.id}" data-name="${course.name}" data-fees="${course.fees}">
                    انتخاب درس
                </button>
            `;
            courseList.appendChild(courseRow);
        });

        // اضافه کردن event listener به دکمه‌ها
        document.querySelectorAll('.select-btn').forEach(button => {
            button.addEventListener('click', function() {
                const courseId = this.getAttribute('data-id');
                const courseName = this.getAttribute('data-name');
                const courseFees = this.getAttribute('data-fees');
                selectCourse(courseId, courseName, courseFees);
            });
        });

        document.getElementById('courseModal').style.display = 'block';
    })
    .catch(error => {
        console.error('Error:', error);
        alert('خطا در جستجوی درس: ' + error.message);
    });
}

// تابع انتخاب درس
function selectCourse(courseId, courseName, courseFees) {
    if (!courseId) {
        alert('خطا: شناسه درس نامعتبر است');
        return;
    }

    const confirmSelection = confirm(`آیا می‌خواهید درس "${courseName}" را انتخاب کنید؟\nشهریه متغیر: ${courseFees ? parseInt(courseFees).toLocaleString() + ' تومان' : 'نامشخص'}`);
    if (!confirmSelection) return;

    const csrfToken = document.querySelector('meta[name="csrf-token"]').content;

    fetch('/courses/select_courses/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify({ course_id: courseId })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(`${data.message}\nبدهی جدید: ${parseInt(data.new_debt).toLocaleString()} تومان`);

            // به‌روزرسانی اطلاعات مالی بدون نیاز به رفرش صفحه
            updateFinancialInfo({
                fixed_fee: data.fixed_fee ? parseInt(data.fixed_fee).toLocaleString() + ' تومان' : '0 تومان',
                variable_fees: data.variable_fees ? parseInt(data.variable_fees).toLocaleString() + ' تومان' : '0 تومان',
                total_debt: data.new_debt ? parseInt(data.new_debt).toLocaleString() + ' تومان' : '0 تومان'
            });

            // رفرش لیست دروس (در صورت نیاز)
            setTimeout(() => {
                location.reload();
            }, 2000);
        } else {
            alert(data.error || 'خطا در انتخاب درس');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('خطا در ارتباط با سرور');
    });
}

// تابع به‌روزرسانی اطلاعات مالی
function updateFinancialInfo(data) {
    if (data.fixed_fee) {
        document.querySelector('.financial-details p:nth-child(1)').innerHTML =
            `<strong>شهریه ثابت:</strong> ${data.fixed_fee}`;
    }
    if (data.variable_fees) {
        document.querySelector('.financial-details p:nth-child(2)').innerHTML =
            `<strong>شهریه متغیر دروس:</strong> ${data.variable_fees}`;
    }
    if (data.total_debt) {
        document.querySelector('.financial-details .total-debt').innerHTML =
            `<strong>کل بدهی:</strong> ${data.total_debt}`;
    }
}

// تابع بستن مودال
function closeModal() {
    document.getElementById('courseModal').style.display = 'none';
}

// بستن مودال با کلیک خارج از آن
window.onclick = function(event) {
    const modal = document.getElementById('courseModal');
    if (event.target === modal) {
        closeModal();
    }
}