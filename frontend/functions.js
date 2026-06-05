let Address = "";
let FirstName = "";
let LastName = "";
let serverUrl = "http://localhost:8080";
const LINK_REDIRECT_PLACEHOLDER = "http:///localhost:80/uh-oh.html";
const API_ENDPOINT = serverUrl + "/add_user_and_send_attack";

document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('email-capture');
  const emailInput = document.getElementById('emailInput');
  const firstNameInput = document.getElementById('firstNameInput');
  const lastNameInput = document.getElementById('lastNameInput');
  const submitButton = document.getElementById('emailSubmit');
  const statusEl = document.getElementById('emailStatus');

  if (!form || !emailInput || !firstNameInput || !lastNameInput || !submitButton) {
    return;
  }

  const handleSubmit = async (event) => {
    event.preventDefault();
    Address = (emailInput.value || '').trim();
    FirstName = (firstNameInput.value || '').trim();
    LastName = (lastNameInput.value || '').trim();

    const capturedDetails = { email: Address, firstName: FirstName, lastName: LastName };

    if (statusEl) {
      const hasDetails = Address || FirstName || LastName;
      statusEl.textContent = hasDetails
        ? `Stored: ${FirstName} ${LastName} <${Address}>. Sending to server...`
        : 'No contact details captured yet.';
      statusEl.dataset.details = JSON.stringify(capturedDetails);
    }

    if (!Address || !FirstName || !LastName) {
      return;
    }

    try {
      let payload = {
        user_fname: FirstName,
        user_lname: LastName,
        user_email: Address,
        link_redirect: LINK_REDIRECT_PLACEHOLDER
      };
      console.log(payload);

      const response = await fetch(API_ENDPOINT, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(payload)
      });

      const responseBody = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(responseBody?.error || `Request failed: ${response.status}`);
      }

      console.log('Backend response:', responseBody);

      if (statusEl) {
        statusEl.textContent = `Stored and sent: ${FirstName} ${LastName} <${Address}>`;
        statusEl.dataset.details = JSON.stringify({
          ...capturedDetails,
          response: responseBody
        });
      }
    } catch (error) {
      console.error('Failed to send details:', error);
      if (statusEl) {
        statusEl.textContent = `Failed to send details: ${error.message}`;
      }
    }
  };

  form.addEventListener('submit', handleSubmit);
});
