//
//  OCMWebViewFactory.h
//  Objective-C iOS WKWebView 合规模板
//
//  统一创建 WKWebViewConfiguration 和 OCMWebView。
//  共享 processPool/dataStore/cookie/policy，不共享 WKWebView 实例。
//

#import <Foundation/Foundation.h>
#import <WebKit/WebKit.h>

@class OCMWebCookieCoordinator;
@class OCMWebSecurityPolicy;
@class OCMWebView;

NS_ASSUME_NONNULL_BEGIN

@interface OCMWebViewFactory : NSObject

@property (nonatomic, strong, readonly) WKProcessPool *processPool;
@property (nonatomic, strong, readonly) WKWebsiteDataStore *websiteDataStore;
@property (nonatomic, strong, readonly) OCMWebSecurityPolicy *securityPolicy;
@property (nonatomic, strong, readonly) OCMWebCookieCoordinator *cookieCoordinator;

- (instancetype)init NS_UNAVAILABLE;

- (instancetype)initWithSecurityPolicy:(OCMWebSecurityPolicy *)securityPolicy
                     cookieCoordinator:(OCMWebCookieCoordinator *)cookieCoordinator;

- (instancetype)initWithProcessPool:(WKProcessPool *)processPool
                   websiteDataStore:(WKWebsiteDataStore *)websiteDataStore
                      securityPolicy:(OCMWebSecurityPolicy *)securityPolicy
                   cookieCoordinator:(OCMWebCookieCoordinator *)cookieCoordinator NS_DESIGNATED_INITIALIZER;

- (WKWebViewConfiguration *)configurationWithScriptMessageHandler:(id<WKScriptMessageHandler> _Nullable)scriptMessageHandler
                                                     messageNames:(NSArray<NSString *> *)messageNames;

- (OCMWebView *)webViewWithFrame:(CGRect)frame
            scriptMessageHandler:(id<WKScriptMessageHandler> _Nullable)scriptMessageHandler
                    messageNames:(NSArray<NSString *> *)messageNames;

@end

NS_ASSUME_NONNULL_END
