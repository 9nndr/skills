//
//  OCMWebViewFactory.m
//  Objective-C iOS WKWebView 合规模板
//

#import "OCMWebViewFactory.h"

#import "OCMWeakScriptMessageDelegate.h"
#import "OCMWebCookieCoordinator.h"
#import "OCMWebSecurityPolicy.h"
#import "OCMWebView.h"

@interface OCMWebViewFactory ()
@property (nonatomic, strong, readwrite) WKProcessPool *processPool;
@property (nonatomic, strong, readwrite) WKWebsiteDataStore *websiteDataStore;
@property (nonatomic, strong, readwrite) OCMWebSecurityPolicy *securityPolicy;
@property (nonatomic, strong, readwrite) OCMWebCookieCoordinator *cookieCoordinator;
@end

@implementation OCMWebViewFactory

- (instancetype)initWithSecurityPolicy:(OCMWebSecurityPolicy *)securityPolicy
                     cookieCoordinator:(OCMWebCookieCoordinator *)cookieCoordinator {
    return [self initWithProcessPool:[[WKProcessPool alloc] init]
                    websiteDataStore:WKWebsiteDataStore.defaultDataStore
                       securityPolicy:securityPolicy
                    cookieCoordinator:cookieCoordinator];
}

- (instancetype)initWithProcessPool:(WKProcessPool *)processPool
                   websiteDataStore:(WKWebsiteDataStore *)websiteDataStore
                      securityPolicy:(OCMWebSecurityPolicy *)securityPolicy
                   cookieCoordinator:(OCMWebCookieCoordinator *)cookieCoordinator {
    self = [super init];
    if (self) {
        _processPool = processPool;
        _websiteDataStore = websiteDataStore;
        _securityPolicy = securityPolicy;
        _cookieCoordinator = cookieCoordinator;
    }
    return self;
}

- (WKWebViewConfiguration *)configurationWithScriptMessageHandler:(id<WKScriptMessageHandler> _Nullable)scriptMessageHandler
                                                     messageNames:(NSArray<NSString *> *)messageNames {
    WKWebViewConfiguration *configuration = [[WKWebViewConfiguration alloc] init];
    configuration.processPool = self.processPool;
    configuration.websiteDataStore = self.websiteDataStore;
    configuration.preferences.javaScriptCanOpenWindowsAutomatically = NO;

    WKUserContentController *userContentController = [[WKUserContentController alloc] init];
    if (scriptMessageHandler) {
        OCMWeakScriptMessageDelegate *weakDelegate = [OCMWeakScriptMessageDelegate delegateWithTarget:scriptMessageHandler
                                                                                       securityPolicy:self.securityPolicy];
        for (NSString *name in [self allowedUniqueMessageNamesFromNames:messageNames]) {
            if (![self.securityPolicy allowsScriptMessageName:name]) {
                continue;
            }
            [userContentController addScriptMessageHandler:weakDelegate name:name];
        }
    }
    configuration.userContentController = userContentController;

    return configuration;
}

- (OCMWebView *)webViewWithFrame:(CGRect)frame
            scriptMessageHandler:(id<WKScriptMessageHandler> _Nullable)scriptMessageHandler
                    messageNames:(NSArray<NSString *> *)messageNames {
    NSArray<NSString *> *registeredMessageNames = [self allowedUniqueMessageNamesFromNames:messageNames];
    WKWebViewConfiguration *configuration = [self configurationWithScriptMessageHandler:scriptMessageHandler
                                                                          messageNames:registeredMessageNames];
    return [[OCMWebView alloc] initWithFrame:frame
                                configuration:configuration
                               securityPolicy:self.securityPolicy
                            cookieCoordinator:self.cookieCoordinator
                           scriptMessageNames:registeredMessageNames];
}

- (NSArray<NSString *> *)allowedUniqueMessageNamesFromNames:(NSArray<NSString *> *)messageNames {
    NSMutableArray<NSString *> *result = [NSMutableArray arrayWithCapacity:messageNames.count];
    NSMutableSet<NSString *> *seenNames = [NSMutableSet setWithCapacity:messageNames.count];
    for (NSString *name in messageNames) {
        if (![name isKindOfClass:NSString.class] || ![self.securityPolicy allowsScriptMessageName:name] || [seenNames containsObject:name]) {
            continue;
        }

        [seenNames addObject:name];
        [result addObject:name];
    }
    return [result copy];
}

@end
