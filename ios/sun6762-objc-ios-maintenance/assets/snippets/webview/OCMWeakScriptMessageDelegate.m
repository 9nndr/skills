//
//  OCMWeakScriptMessageDelegate.m
//  Objective-C iOS WKWebView 合规模板
//

#import "OCMWeakScriptMessageDelegate.h"

#import "OCMWebSecurityPolicy.h"

@interface OCMWeakScriptMessageDelegate ()
@property (nonatomic, weak, readwrite, nullable) id<WKScriptMessageHandler> target;
@property (nonatomic, strong, readwrite, nullable) OCMWebSecurityPolicy *securityPolicy;
@end

@implementation OCMWeakScriptMessageDelegate

+ (instancetype)delegateWithTarget:(id<WKScriptMessageHandler>)target
                    securityPolicy:(OCMWebSecurityPolicy * _Nullable)securityPolicy {
    NSParameterAssert(target);
    return [[self alloc] initWithTarget:target securityPolicy:securityPolicy];
}

- (instancetype)initWithTarget:(id<WKScriptMessageHandler>)target
                securityPolicy:(OCMWebSecurityPolicy * _Nullable)securityPolicy {
    self = [super init];
    if (self) {
        NSParameterAssert(target);
        _target = target;
        _securityPolicy = securityPolicy;
    }
    return self;
}

- (void)userContentController:(WKUserContentController *)userContentController
      didReceiveScriptMessage:(WKScriptMessage *)message {
    id<WKScriptMessageHandler> target = self.target;
    if (!target) {
        return;
    }

    NSURL *sourceURL = message.frameInfo.request.URL;
    if (self.securityPolicy && ![self.securityPolicy allowsScriptMessageWithName:message.name
                                                                            body:message.body
                                                                       sourceURL:sourceURL]) {
        return;
    }

    [target userContentController:userContentController didReceiveScriptMessage:message];
}

@end
