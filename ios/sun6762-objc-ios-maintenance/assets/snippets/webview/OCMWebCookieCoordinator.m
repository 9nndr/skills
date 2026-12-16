//
//  OCMWebCookieCoordinator.m
//  Objective-C iOS WKWebView 合规模板
//
//  业务项目可以在这里接入自己的登录态、cookie domain/path 策略和日志。
//

#import "OCMWebCookieCoordinator.h"

@interface OCMWebCookieCoordinator ()
@property (nonatomic, strong, readwrite) NSHTTPCookieStorage *cookieStorage;
@end

@implementation OCMWebCookieCoordinator

+ (instancetype)coordinatorWithCookieStorage:(NSHTTPCookieStorage *)cookieStorage {
    return [[self alloc] initWithCookieStorage:cookieStorage];
}

- (instancetype)initWithCookieStorage:(NSHTTPCookieStorage *)cookieStorage {
    self = [super init];
    if (self) {
        _cookieStorage = cookieStorage;
    }
    return self;
}

- (NSMutableURLRequest *)requestByAttachingCookiesToRequest:(NSURLRequest *)request {
    NSMutableURLRequest *mutableRequest = [request mutableCopy];
    NSURL *URL = request.URL;
    if (!URL) {
        return mutableRequest;
    }

    NSArray<NSHTTPCookie *> *cookies = [self.cookieStorage cookiesForURL:URL];
    if (cookies.count == 0) {
        return mutableRequest;
    }

    NSDictionary<NSString *, NSString *> *headers = [NSHTTPCookie requestHeaderFieldsWithCookies:cookies];
    for (NSString *key in headers) {
        [mutableRequest setValue:headers[key] forHTTPHeaderField:key];
    }
    return mutableRequest;
}

- (void)syncCookiesForURL:(NSURL *)URL
                toWebView:(WKWebView *)webView
               completion:(OCMWebCookieCompletion _Nullable)completion {
    NSArray<NSHTTPCookie *> *cookies = URL ? [self.cookieStorage cookiesForURL:URL] : @[];
    if (cookies.count == 0) {
        [self ocm_callCompletionOnMainQueue:completion];
        return;
    }

    if (@available(iOS 11.0, *)) {
        WKHTTPCookieStore *cookieStore = webView.configuration.websiteDataStore.httpCookieStore;
        dispatch_group_t group = dispatch_group_create();
        for (NSHTTPCookie *cookie in cookies) {
            dispatch_group_enter(group);
            [cookieStore setCookie:cookie completionHandler:^{
                dispatch_group_leave(group);
            }];
        }
        dispatch_group_notify(group, dispatch_get_main_queue(), ^{
            if (completion) {
                completion();
            }
        });
        return;
    }

    [self ocm_callCompletionOnMainQueue:completion];
}

- (void)removeCookiesForURL:(NSURL *)URL
              fromDataStore:(WKWebsiteDataStore *)dataStore
       includeNativeStorage:(BOOL)includeNativeStorage
                 completion:(OCMWebCookieCompletion _Nullable)completion {
    if (includeNativeStorage) {
        NSArray<NSHTTPCookie *> *nativeCookies = [self.cookieStorage cookiesForURL:URL];
        for (NSHTTPCookie *cookie in nativeCookies) {
            [self.cookieStorage deleteCookie:cookie];
        }
    }

    if (@available(iOS 11.0, *)) {
        WKHTTPCookieStore *cookieStore = dataStore.httpCookieStore;
        [cookieStore getAllCookies:^(NSArray<NSHTTPCookie *> *cookies) {
            dispatch_group_t group = dispatch_group_create();
            for (NSHTTPCookie *cookie in cookies) {
                if (![self ocm_cookie:cookie matchesURL:URL]) {
                    continue;
                }

                dispatch_group_enter(group);
                [cookieStore deleteCookie:cookie completionHandler:^{
                    dispatch_group_leave(group);
                }];
            }
            dispatch_group_notify(group, dispatch_get_main_queue(), ^{
                if (completion) {
                    completion();
                }
            });
        }];
        return;
    }

    [self ocm_callCompletionOnMainQueue:completion];
}

- (void)removeAllWebDataFromDataStore:(WKWebsiteDataStore *)dataStore
                            completion:(OCMWebCookieCompletion _Nullable)completion {
    NSSet<NSString *> *dataTypes = [WKWebsiteDataStore allWebsiteDataTypes];
    [dataStore removeDataOfTypes:dataTypes
                   modifiedSince:NSDate.distantPast
               completionHandler:^{
                   if (completion) {
                       dispatch_async(dispatch_get_main_queue(), completion);
                   }
               }];
}

- (BOOL)ocm_cookie:(NSHTTPCookie *)cookie matchesURL:(NSURL *)URL {
    NSString *host = URL.host.lowercaseString;
    if (host.length == 0) {
        return NO;
    }

    NSString *domain = cookie.domain.lowercaseString;
    if ([domain hasPrefix:@"."]) {
        domain = [domain substringFromIndex:1];
    }

    return [host isEqualToString:domain] || [host hasSuffix:[@"." stringByAppendingString:domain]];
}

- (void)ocm_callCompletionOnMainQueue:(OCMWebCookieCompletion _Nullable)completion {
    if (!completion) {
        return;
    }

    if ([NSThread isMainThread]) {
        completion();
        return;
    }

    dispatch_async(dispatch_get_main_queue(), completion);
}

@end
