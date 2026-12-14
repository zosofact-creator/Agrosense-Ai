
    // Simulate loading resources and check authentication state
    setTimeout(() => {
      const savedName = localStorage.getItem('agro_user_name');
      if (!savedName) {
        window.location.href = 'pages/onboarding.html';
      } else {
        window.location.href = 'pages/dashboard.html';
      }
    }, 2500);
  