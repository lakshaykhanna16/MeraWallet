// show / hide password
const passwordInput = document.querySelector('#password');
const showButton = document.querySelector('#show-password');

showButton.addEventListener('click', function() {

    if (passwordInput.type === 'password') {
        passwordInput.type = 'text';
        showButton.textContent = 'Hide';
    } else {
        passwordInput.type = 'password';
        showButton.textContent = 'Show';
    }

});
