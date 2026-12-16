---
parent-skill: forms
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/forms/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Validate submitted input through the form vs trusting raw POST

_A controller processes a submitted contact form with an email field._

## GOOD

```php version=8.1
$form = $this->formElementManager->get(ContactForm::class);
$form->setData($request->getPost());

if ($form->isValid()) {
    $data = $form->getData();          // filtered + validated
    $this->mailer->send($data['email'], $data['message']);
    return $this->redirect()->toRoute('contact/thanks');
}

// invalid: re-render with messages (view helpers escape output)
return new ViewModel(['form' => $form]);
```

## BAD

```php version=8.1
// Trusts raw request data: no filtering, no validation, no CSRF check.
$email = $request->getPost('email');
$this->mailer->send($email, $request->getPost('message'));
```

## WHY

The good path runs the input filter through `isValid()` and reads only `getData()`,
so values are filtered, validated, and CSRF-checked before use. The wrong path pulls
raw POST values straight through, leaving the endpoint open to malformed input,
header injection, and forged cross-site submissions.
