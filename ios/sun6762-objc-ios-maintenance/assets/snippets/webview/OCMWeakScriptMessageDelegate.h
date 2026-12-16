//
//  OCMWeakScriptMessageDelegate.h
//  Objective-C iOS WKWebView 合规模板
//
//  WKUserContentController 会强持有 script message handler。
//  这个 weak delegate 用来打断 WebView -> userContentController -> handler -> owner 的循环引用。
//

#import <Foundation/Foundation.h>
#import <WebKit/WebKit.h>

@class OCMWebSecurityPolicy;

NS_ASSUME_NONNULL_BEGIN

@interface OCMWeakScriptMessageDelegate : NSObject <WKScriptMessageHandler>

+ (instancetype)delegateWithTarget:(id<WKScriptMessageHandler>)target
                    securityPolicy:(OCMWebSecurityPolicy * _Nullable)securityPolicy;

- (instancetype)initWithTarget:(id<WKScriptMessageHandler>)target
                securityPolicy:(OCMWebSecurityPolicy * _Nullable)securityPolicy NS_DESIGNATED_INITIALIZER;

- (instancetype)init NS_UNAVAILABLE;

@property (nonatomic, weak, readonly, nullable) id<WKScriptMessageHandler> target;
@property (nonatomic, strong, readonly, nullable) OCMWebSecurityPolicy *securityPolicy;

@end

NS_ASSUME_NONNULL_END
