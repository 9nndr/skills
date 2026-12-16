//
//  OCMWebSecurityPolicy.m
//  Objective-C iOS WKWebView 合规模板
//
//  白名单必须由业务项目显式配置。不要把任意 host、任意 message name 当成默认允许。
//

#import "OCMWebSecurityPolicy.h"

static NSUInteger const OCMDefaultMaximumScriptMessageBodyLength = 64 * 1024;

@implementation OCMWebSecurityPolicy

+ (instancetype)policyWithAllowedHosts:(NSSet<NSString *> *)allowedHosts
                    scriptMessageNames:(NSSet<NSString *> *)scriptMessageNames {
    return [[self alloc] initWithAllowedSchemes:[NSSet setWithObjects:@"https", nil]
                                   allowedHosts:allowedHosts
                       allowedScriptMessageNames:scriptMessageNames
                  maximumScriptMessageBodyLength:OCMDefaultMaximumScriptMessageBodyLength];
}

- (instancetype)initWithAllowedSchemes:(NSSet<NSString *> *)allowedSchemes
                          allowedHosts:(NSSet<NSString *> *)allowedHosts
              allowedScriptMessageNames:(NSSet<NSString *> *)allowedScriptMessageNames
         maximumScriptMessageBodyLength:(NSUInteger)maximumScriptMessageBodyLength {
    self = [super init];
    if (self) {
        _allowedSchemes = [self.class ocm_lowercaseSetFromSet:allowedSchemes];
        _allowedHosts = [self.class ocm_lowercaseSetFromSet:allowedHosts];
        _allowedScriptMessageNames = [allowedScriptMessageNames copy];
        _maximumScriptMessageBodyLength = maximumScriptMessageBodyLength > 0 ? maximumScriptMessageBodyLength : OCMDefaultMaximumScriptMessageBodyLength;
    }
    return self;
}

- (BOOL)allowsURL:(NSURL *)URL {
    NSString *scheme = URL.scheme.lowercaseString;
    if (scheme.length == 0 || ![self.allowedSchemes containsObject:scheme]) {
        return NO;
    }

    NSString *host = URL.host.lowercaseString;
    if (host.length == 0) {
        return YES;
    }

    return [self allowsHost:host];
}

- (BOOL)allowsScriptMessageName:(NSString *)name {
    return name.length > 0 && [self.allowedScriptMessageNames containsObject:name];
}

- (BOOL)allowsScriptMessageBody:(id)body {
    if (!body || body == NSNull.null) {
        return YES;
    }

    if ([body isKindOfClass:NSString.class]) {
        return [(NSString *)body lengthOfBytesUsingEncoding:NSUTF8StringEncoding] <= self.maximumScriptMessageBodyLength;
    }

    if ([body isKindOfClass:NSData.class]) {
        return [(NSData *)body length] <= self.maximumScriptMessageBodyLength;
    }

    if ([body isKindOfClass:NSNumber.class]) {
        return YES;
    }

    if ([NSJSONSerialization isValidJSONObject:body]) {
        NSData *data = [NSJSONSerialization dataWithJSONObject:body options:0 error:nil];
        return data.length <= self.maximumScriptMessageBodyLength;
    }

    return NO;
}

- (BOOL)allowsScriptMessageWithName:(NSString *)name
                               body:(id)body
                          sourceURL:(NSURL * _Nullable)sourceURL {
    if (![self allowsScriptMessageName:name]) {
        return NO;
    }

    if (sourceURL && ![self allowsURL:sourceURL]) {
        return NO;
    }

    return [self allowsScriptMessageBody:body];
}

- (BOOL)allowsHost:(NSString *)host {
    if ([self.allowedHosts containsObject:host]) {
        return YES;
    }

    for (NSString *allowedHost in self.allowedHosts) {
        if (![allowedHost hasPrefix:@"*."]) {
            continue;
        }

        NSString *suffix = [allowedHost substringFromIndex:1];
        if ([host hasSuffix:suffix] && host.length > suffix.length) {
            return YES;
        }
    }

    return NO;
}

+ (NSSet<NSString *> *)ocm_lowercaseSetFromSet:(NSSet<NSString *> *)set {
    NSMutableSet<NSString *> *result = [NSMutableSet setWithCapacity:set.count];
    for (NSString *value in set) {
        if (![value isKindOfClass:NSString.class] || value.length == 0) {
            continue;
        }
        [result addObject:value.lowercaseString];
    }
    return [result copy];
}

@end
