//
//  OCMWebCookieCoordinator.h
//  Objective-C iOS WKWebView 合规模板
//
//  负责 native cookie 与 WKHTTPCookieStore 的显式同步。
//  不要假设 NSHTTPCookieStorage 和 WKWebView 会自动完全同步。
//

#import <Foundation/Foundation.h>
#import <WebKit/WebKit.h>

NS_ASSUME_NONNULL_BEGIN

typedef void (^OCMWebCookieCompletion)(void);

@interface OCMWebCookieCoordinator : NSObject

@property (nonatomic, strong, readonly) NSHTTPCookieStorage *cookieStorage;

+ (instancetype)coordinatorWithCookieStorage:(NSHTTPCookieStorage *)cookieStorage;

- (instancetype)initWithCookieStorage:(NSHTTPCookieStorage *)cookieStorage NS_DESIGNATED_INITIALIZER;
- (instancetype)init NS_UNAVAILABLE;

- (NSMutableURLRequest *)requestByAttachingCookiesToRequest:(NSURLRequest *)request;

- (void)syncCookiesForURL:(NSURL *)URL
                toWebView:(WKWebView *)webView
               completion:(OCMWebCookieCompletion _Nullable)completion;

- (void)removeCookiesForURL:(NSURL *)URL
              fromDataStore:(WKWebsiteDataStore *)dataStore
       includeNativeStorage:(BOOL)includeNativeStorage
                 completion:(OCMWebCookieCompletion _Nullable)completion;

- (void)removeAllWebDataFromDataStore:(WKWebsiteDataStore *)dataStore
                            completion:(OCMWebCookieCompletion _Nullable)completion;

@end

NS_ASSUME_NONNULL_END
