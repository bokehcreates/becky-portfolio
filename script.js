
        // Smooth scroll to section
        function scrollToSection(sectionId) {
            const section = document.getElementById(sectionId);
            if (section) {
                section.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        }

        // Tab switching (legacy - keeping for now)
        function showTab(tabName) {
            // Hide all content sections
            const sections = document.querySelectorAll('.content-section');
            sections.forEach(section => section.classList.remove('active'));

            // Remove active class from all tabs
            const tabs = document.querySelectorAll('.tab');
            tabs.forEach(tab => tab.classList.remove('active'));

            // Show selected section
            document.getElementById(tabName).classList.add('active');

            // Highlight active tab
            event.target.classList.add('active');
        }

        // Slideshow functionality
        function changeSlide(projectIndex, direction) {
            const project = document.querySelectorAll('.project')[projectIndex];
            const slides = project.querySelectorAll('.slide');
            const dots = project.querySelectorAll('.dot');

            let currentIndex = 0;
            slides.forEach((slide, index) => {
                if (slide.classList.contains('active')) {
                    currentIndex = index;
                }
            });

            slides[currentIndex].classList.remove('active');
            dots[currentIndex].classList.remove('active');
            dots[currentIndex].setAttribute('aria-selected', 'false');

            let newIndex = currentIndex + direction;
            if (newIndex >= slides.length) newIndex = 0;
            if (newIndex < 0) newIndex = slides.length - 1;

            slides[newIndex].classList.add('active');
            dots[newIndex].classList.add('active');
            dots[newIndex].setAttribute('aria-selected', 'true');
        }

        function goToSlide(projectIndex, slideIndex) {
            const project = document.querySelectorAll('.project')[projectIndex];
            const slides = project.querySelectorAll('.slide');
            const dots = project.querySelectorAll('.dot');

            slides.forEach(slide => slide.classList.remove('active'));
            dots.forEach(dot => {
                dot.classList.remove('active');
                dot.setAttribute('aria-selected', 'false');
            });

            slides[slideIndex].classList.add('active');
            dots[slideIndex].classList.add('active');
            dots[slideIndex].setAttribute('aria-selected', 'true');
        }

// Lightbox for project and DJ page galleries: click a photo to view it full size,
// with previous/next buttons, arrow keys, Esc to close, and swipe on touch screens.
(function () {
    const items = Array.from(document.querySelectorAll('.film-gallery a, .dj-reel a:not([data-clone])'));
    if (!items.length) return;

    const box = document.createElement('div');
    box.className = 'lightbox';
    box.hidden = true;
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-modal', 'true');
    box.setAttribute('aria-label', 'Photo viewer');
    box.innerHTML =
        '<img class="lightbox-img" alt="">' +
        '<button type="button" class="lightbox-btn lightbox-close" aria-label="Close">&times;</button>' +
        '<button type="button" class="lightbox-btn lightbox-prev" aria-label="Previous photo">&#8249;</button>' +
        '<button type="button" class="lightbox-btn lightbox-next" aria-label="Next photo">&#8250;</button>' +
        '<div class="lightbox-counter" aria-live="polite"></div>';
    document.body.appendChild(box);

    const img = box.querySelector('.lightbox-img');
    const counter = box.querySelector('.lightbox-counter');
    const closeBtn = box.querySelector('.lightbox-close');
    const prevBtn = box.querySelector('.lightbox-prev');
    const nextBtn = box.querySelector('.lightbox-next');
    const buttons = [closeBtn, prevBtn, nextBtn];
    const single = items.length === 1;
    prevBtn.hidden = nextBtn.hidden = single;

    let index = 0;
    let lastFocus = null;

    function show(i) {
        index = (i + items.length) % items.length;
        const thumb = items[index].querySelector('img');
        img.src = items[index].href;
        img.alt = thumb ? thumb.alt : '';
        counter.textContent = single ? '' : (index + 1) + ' / ' + items.length;
    }

    function open(i) {
        lastFocus = document.activeElement;
        show(i);
        box.hidden = false;
        document.body.classList.add('lightbox-open');
        closeBtn.focus();
    }

    function close() {
        box.hidden = true;
        document.body.classList.remove('lightbox-open');
        img.removeAttribute('src');
        if (lastFocus) lastFocus.focus();
    }

    items.forEach((item, i) => {
        item.addEventListener('click', e => {
            e.preventDefault();
            open(i);
        });
    });

    // DJ strip: the repeated copies open the matching original photo
    document.querySelectorAll('.dj-reel a[data-clone]').forEach(clone => {
        clone.addEventListener('click', e => {
            e.preventDefault();
            open(Number(clone.dataset.index));
        });
    });

    closeBtn.addEventListener('click', close);
    prevBtn.addEventListener('click', () => show(index - 1));
    nextBtn.addEventListener('click', () => show(index + 1));
    box.addEventListener('click', e => { if (e.target === box) close(); });

    document.addEventListener('keydown', e => {
        if (box.hidden) return;
        if (e.key === 'Escape') close();
        else if (e.key === 'ArrowLeft' && !single) show(index - 1);
        else if (e.key === 'ArrowRight' && !single) show(index + 1);
        else if (e.key === 'Tab') {
            // keep focus inside the viewer
            const visible = buttons.filter(b => !b.hidden);
            const pos = visible.indexOf(document.activeElement);
            e.preventDefault();
            visible[(pos + (e.shiftKey ? -1 : 1) + visible.length) % visible.length].focus();
        }
    });

    let touchX = null;
    box.addEventListener('touchstart', e => { touchX = e.touches[0].clientX; }, { passive: true });
    box.addEventListener('touchend', e => {
        if (touchX === null || single) return;
        const dx = e.changedTouches[0].clientX - touchX;
        if (Math.abs(dx) > 50) show(index + (dx < 0 ? 1 : -1));
        touchX = null;
    });
})();
