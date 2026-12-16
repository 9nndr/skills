---
parent-skill: validation
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/validation/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Shape rules plus a uniqueness rule vs unique in the wrong place

_A Users table must require a well-formed, unique email._

## GOOD

```php version=8.1
public function validationDefault(Validator $validator): Validator
{
    return $validator
        ->requirePresence('email')
        ->notEmptyString('email')
        ->email('email');           // shape check at marshalling
}

public function buildRules(RulesChecker $rules): RulesChecker
{
    $rules->add($rules->isUnique(['email'])); // integrity check at save
    return $rules;
}
```

## BAD

```php version=8.1
public function validationDefault(Validator $validator): Validator
{
    // Uniqueness has no DB access at marshalling time; it races and cannot
    // guarantee integrity — it belongs in buildRules(), not here.
    return $validator->add('email', 'unique', [
        'rule' => fn ($value) => $this->find()->where(['email' => $value])->count() === 0,
    ]);
}
```

## WHY

The good version keeps format checks in the Validator (run during marshalling) and
the uniqueness check in `buildRules()` (run atomically at save, backed by a DB index).
The wrong version puts uniqueness in the Validator, where it queries outside the save
transaction and races two concurrent registrations into duplicate rows.
