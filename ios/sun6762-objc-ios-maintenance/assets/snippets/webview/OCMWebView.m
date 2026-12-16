//
//  OCMWebView.m
//  Objective-C iOS WKWebView 合规模板
//
//  子类只处理页面级公共能力。业务路由、支付、分享等 native 能力由页面 owner 实现。
//

#import "OCMWebView.h"

#import "OCMWebCookieCoordinator.h"
#import "OCMWebSecurityPolicy.h"

static void *OCMWebViewKVOContext = &OCMWebViewKVOContext;

@interface OCMWebView ()
@property (nonatomic, strong, readwrite) OCMWebSecurityPolicy *securityPolicy;
@property (nonatomic, strong, readwrite) OCMWebCookieCoordinator *cookieCoordinator;
@property (nonatomic, copy, readwrite) NSArray<NSString *> *scriptMessageNames;
@property (nonatomic, assign) BOOL observingWebState;
@property (nonatomic, assign) BOOL tornDown;
@end

@implementation OCMWebView

- (instancetype)initWithFrame:(CGRect)frame
                 configuration:(WKWebViewConfiguration *)configuration
                securityPolicy:(OCMWebSecurityPolicy *)securityPolicy
             cookieCoordinator:(OCMWebCookieCoordinator *)cookieCoordinator
            scriptMessageNames:(NSArray<NSString *> *)scriptMessageNames {
    NSParameterAssert(configuration);
    NSParameterAssert(securityPolicy);
    NSParameterAssert(cookieCoordinator);
    NSParameterAssert(scriptMessageNames);

    self = [super initWithFrame:frame configuration:configuration];
    if (self) {
        for (NSString *name in scriptMessageNames) {
            NSParameterAssert([name isKindOfClass:NSString.class] && name.length > 0);
        }

        _securityPolicy = securityPolicy;
        _cookieCoordinator = cookieCoordinator;
        _scriptMessageNames = [scriptMessageNames copy];
        [self startObservingWebState];
    }
    return self;
}

- (void)dealloc {
    [self teardown];
}

- (BOOL)canLoadURL:(NSURL *)URL {
    return URL && [self.securityPolicy allowsURL:URL];
}

- (WKNavigation *)loadRequest:(NSURLRequest *)request {
    return [self loadRequestIfAllowed:request];
}

- (nullable WKNavigation *)loadRequestIfAllowed:(NSURLRequest *)request {
    NSURL *URL = request.URL;
    if (![self canLoadURL:URL]) {
        if (URL && self.blockedURLHandler) {
            self.blockedURLHandler(self, URL);
        }
        return nil;
    }

    NSURLRequest *requestWithCookies = [self.cookieCoordinator requestByAttachingCookiesToRequest:request];
    return [super loadRequest:requestWithCookies];
}

- (void)loadRequestAfterSyncingCookies:(NSURLRequest *)request {
    NSURL *URL = request.URL;
    if (![self canLoadURL:URL]) {
        if (URL && self.blockedURLHandler) {
            self.blockedURLHandler(self, URL);
        }
        return;
    }

    __weak typeof(self) weakSelf = self;
    [self.cookieCoordinator syncCookiesForURL:URL toWebView:self completion:^{
        __strong typeof(weakSelf) self = weakSelf;
        if (!self || self.tornDown) {
            return;
        }

        [self loadRequestIfAllowed:request];
    }];
}

- (void)teardown {
    if (self.tornDown) {
        return;
    }

    self.tornDown = YES;
    [self stopLoading];
    self.navigationDelegate = nil;
    self.UIDelegate = nil;
    self.progressChangedHandler = nil;
    self.titleChangedHandler = nil;
    self.blockedURLHandler = nil;

    WKUserContentController *userContentController = self.configuration.userContentController;
    for (NSString *name in self.scriptMessageNames) {
        [userContentController removeScriptMessageHandlerForName:name];
    }

    [self stopObservingWebState];
}

- (void)startObservingWebState {
    if (self.observingWebState) {
        return;
    }

    self.observingWebState = YES;
    [self addObserver:self forKeyPath:@"estimatedProgress" options:NSKeyValueObservingOptionNew context:OCMWebViewKVOContext];
    [self addObserver:self forKeyPath:@"title" options:NSKeyValueObservingOptionNew context:OCMWebViewKVOContext];
}

- (void)stopObservingWebState {
    if (!self.observingWebState) {
        return;
    }

    self.observingWebState = NO;
    [self removeObserver:self forKeyPath:@"estimatedProgress" context:OCMWebViewKVOContext];
    [self removeObserver:self forKeyPath:@"title" context:OCMWebViewKVOContext];
}

- (void)observeValueForKeyPath:(NSString *)keyPath
                      ofObject:(id)object
                        change:(NSDictionary<NSKeyValueChangeKey, id> *)change
                       context:(void *)context {
    if (context != OCMWebViewKVOContext) {
        [super observeValueForKeyPath:keyPath ofObject:object change:change context:context];
        return;
    }

    if ([keyPath isEqualToString:@"estimatedProgress"]) {
        if (self.progressChangedHandler) {
            self.progressChangedHandler(self, self.estimatedProgress);
        }
        return;
    }

    if ([keyPath isEqualToString:@"title"]) {
        if (self.titleChangedHandler) {
            self.titleChangedHandler(self, self.title);
        }
    }
}

@end
