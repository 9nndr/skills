//
//  OCMWebView.h
//  Objective-C iOS WKWebView 合规模板
//
//  页面级 WKWebView 子类。不要把它做成全局单例。
//  共享状态应放到 OCMWebViewFactory / OCMWebCookieCoordinator / OCMWebSecurityPolicy。
//

#import <WebKit/WebKit.h>

@class OCMWebCookieCoordinator;
@class OCMWebSecurityPolicy;
@class OCMWebView;

NS_ASSUME_NONNULL_BEGIN

typedef void (^OCMWebViewProgressHandler)(OCMWebView *webView, double progress);
typedef void (^OCMWebViewTitleHandler)(OCMWebView *webView, NSString * _Nullable title);
typedef void (^OCMWebViewBlockedURLHandler)(OCMWebView *webView, NSURL *URL);

@interface OCMWebView : WKWebView

- (instancetype)initWithFrame:(CGRect)frame
                 configuration:(WKWebViewConfiguration *)configuration
                securityPolicy:(OCMWebSecurityPolicy *)securityPolicy
             cookieCoordinator:(OCMWebCookieCoordinator *)cookieCoordinator
            scriptMessageNames:(NSArray<NSString *> *)scriptMessageNames NS_DESIGNATED_INITIALIZER;

- (instancetype)initWithFrame:(CGRect)frame configuration:(WKWebViewConfiguration *)configuration NS_UNAVAILABLE;
- (nullable instancetype)initWithCoder:(NSCoder *)coder NS_UNAVAILABLE;

@property (nonatomic, strong, readonly) OCMWebSecurityPolicy *securityPolicy;
@property (nonatomic, strong, readonly) OCMWebCookieCoordinator *cookieCoordinator;
@property (nonatomic, copy, readonly) NSArray<NSString *> *scriptMessageNames;

@property (nonatomic, copy, nullable) OCMWebViewProgressHandler progressChangedHandler;
@property (nonatomic, copy, nullable) OCMWebViewTitleHandler titleChangedHandler;
@property (nonatomic, copy, nullable) OCMWebViewBlockedURLHandler blockedURLHandler;

- (BOOL)canLoadURL:(NSURL *)URL;
- (nullable WKNavigation *)loadRequestIfAllowed:(NSURLRequest *)request;
- (void)loadRequestAfterSyncingCookies:(NSURLRequest *)request;
- (void)teardown;

@end

NS_ASSUME_NONNULL_END
