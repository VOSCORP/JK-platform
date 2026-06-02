document.addEventListener('DOMContentLoaded', function () {
    // Messages auto-hide
    const messages = document.querySelectorAll('.message');
    messages.forEach(function (msg) {
        setTimeout(function () {
            msg.style.opacity = '0';
            msg.style.transition = 'opacity 0.5s';
            setTimeout(function () { msg.remove(); }, 500);
        }, 4000);
    });

    // Developer fields toggle
    const roleSelect = document.getElementById('id_role');
    if (roleSelect) {
        const developerFields = document.getElementById('developer-fields');
        roleSelect.addEventListener('change', function () {
            developerFields.style.display = this.value === 'developer' ? 'block' : 'none';
        });
    }

    // Reveal-on-scroll for .r elements
    const obs = new IntersectionObserver(function(entries) {
        entries.forEach(function(e) {
            if (e.isIntersecting) {
                e.target.classList.add('in');
                obs.unobserve(e.target);
            }
        });
    }, { threshold: 0.08, rootMargin: '0px 0px -20px 0px' });
    document.querySelectorAll('.r').forEach(el => obs.observe(el));

    // Navbar scroll effect
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        window.addEventListener('scroll', function() {
            navbar.style.background = window.scrollY > 30
                ? 'rgba(247,240,232,0.97)'
                : 'rgba(247,240,232,0.90)';
        });
    }
});
