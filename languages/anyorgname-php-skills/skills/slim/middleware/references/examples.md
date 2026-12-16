---
parent-skill: middleware
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/slim/middleware/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A PSR-15 middleware with before/after logic

_Middleware adds a request id attribute (before) and a timing header (after)._

## GOOD

```php version=7.4
use Psr\Http\Server\MiddlewareInterface;
use Psr\Http\Server\RequestHandlerInterface as Handler;
use Psr\Http\Message\ServerRequestInterface as Request;

final class TimingMiddleware implements MiddlewareInterface {
    public function process(Request $request, Handler $handler): \Psr\Http\Message\ResponseInterface {
        $start = microtime(true);
        $request = $request->withAttribute('rid', bin2hex(random_bytes(4)));
        $response = $handler->handle($request);            // delegate
        $ms = (microtime(true) - $start) * 1000;
        return $response->withHeader('X-Time-Ms', (string) round($ms, 1));
    }
}
```

## BAD

```php version=7.4
final class TimingMiddleware implements MiddlewareInterface {
    public function process(Request $request, Handler $handler): \Psr\Http\Message\ResponseInterface {
        $request->withAttribute('rid', '123');   // discarded, never forwarded
        // never calls $handler->handle() => chain stops, handler never runs
        $GLOBALS['start'] = microtime(true);      // global side effect
        return new \Slim\Psr7\Response();
    }
}
```

## WHY

The good middleware forwards the new request to $handler->handle() (so the attribute reaches the handler), delegates the chain, and decorates the returned response after handle() with a header. The wrong version discards withAttribute() (immutable), never delegates (the handler never runs), and leaks state through a global.
